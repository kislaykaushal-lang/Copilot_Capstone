package com.epam.elms.common.security;

import static org.assertj.core.api.Assertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertAll;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import jakarta.servlet.Filter;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Import;
import org.springframework.core.Ordered;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.context.RequestAttributeSecurityContextRepository;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.RequestPostProcessor;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.context.WebApplicationContext;
import org.springframework.web.filter.OncePerRequestFilter;

/** Runs against the embedded server so that error dispatches behave as they do in production. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@Import({SecurityIntegrationTest.ProbeController.class, SecurityIntegrationTest.ProbeConfiguration.class})
@ExtendWith(OutputCaptureExtension.class)
class SecurityIntegrationTest {

    private static final String FAIL_HEADER = "X-Probe-Fail";

    private static final AtomicInteger CHANGES = new AtomicInteger();

    @RestController
    static class ProbeController {

        private final AuthenticatedContext authenticatedContext;

        ProbeController(AuthenticatedContext authenticatedContext) {
            this.authenticatedContext = authenticatedContext;
        }

        @GetMapping("/probe/me")
        String me() {
            return authenticatedContext.requireUsername();
        }

        @PostMapping("/probe/change")
        void change() {
            CHANGES.incrementAndGet();
        }

        @PostMapping("/probe/forbidden-change")
        @PreAuthorize("denyAll()")
        void forbiddenChange() {
            CHANGES.incrementAndGet();
        }
    }

    @TestConfiguration(proxyBeanMethods = false)
    static class ProbeConfiguration {

        /** Fails ahead of the security filters, so the container has to render the error. */
        @Bean
        FilterRegistrationBean<Filter> failingFilter() {
            FilterRegistrationBean<Filter> registration = new FilterRegistrationBean<>(new OncePerRequestFilter() {
                @Override
                protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response,
                        FilterChain chain) throws ServletException, IOException {
                    if (request.getHeader(FAIL_HEADER) != null) {
                        throw new IllegalStateException("internal-filter-detail");
                    }
                    chain.doFilter(request, response);
                }
            });
            registration.setOrder(Ordered.HIGHEST_PRECEDENCE);
            return registration;
        }
    }

    @Autowired
    private WebApplicationContext context;

    @Autowired
    @Qualifier("springSecurityFilterChain")
    private Filter securityFilterChain;

    @Value("${local.server.port}")
    private int port;

    private final HttpClient client = HttpClient.newHttpClient();

    @BeforeEach
    void reset() {
        CHANGES.set(0);
    }

    @ParameterizedTest
    @CsvSource({
        "GET, /probe/me",
        "POST, /probe/change",
        "PUT, /probe/change",
        "DELETE, /probe/change",
        "GET, /",
        "GET, /does-not-exist",
        "GET, /error",
        "GET, /login",
        "POST, /logout"
    })
    void everyRequestNeedsAuthentication(String method, String path) throws Exception {
        HttpResponse<String> response = send(request(path).method(method, HttpRequest.BodyPublishers.noBody()));

        assertProblem(response, 401, "AUTHENTICATION_FAILED");
        assertThat(response.headers().firstValue("Set-Cookie")).isEmpty();
        assertThat(response.headers().firstValue("Location")).isEmpty();
        assertThat(CHANGES).hasValue(0);
    }

    @ParameterizedTest
    @ValueSource(strings = {"Basic YWxpY2U6d3JvbmctcGFzc3dvcmQ=", "Bearer not-a-real-token", "garbage"})
    void suppliedCredentialsFailExactlyLikeMissingOnes(String authorization) throws Exception {
        HttpResponse<String> without = send(request("/probe/me"));
        HttpResponse<String> with = send(request("/probe/me").header("Authorization", authorization));

        assertProblem(with, 401, "AUTHENTICATION_FAILED");
        assertThat(with.body()).isEqualTo(without.body());
    }

    @Test
    void firewallRejectionKeepsStatusAndFormat() throws Exception {
        HttpResponse<String> response = send(request("/probe/me;matrix=1"));

        assertProblem(response, 400, "INVALID_REQUEST");
        assertThat(response.body()).doesNotContain("Exception", "firewall", "semicolon");
    }

    /** "//" passes the container but is not a valid URI reference, so it cannot be an instance. */
    @Test
    void unparseableRequestUriIsRejectedWithoutAnInstanceOrAnErrorLog(CapturedOutput output) throws Exception {
        HttpResponse<String> response = send(request("//"));

        assertAll(
                () -> assertProblem(response, 400, "INVALID_REQUEST"),
                () -> assertThat(response.body()).doesNotContain("\"instance\""),
                () -> assertThat(output).doesNotContain(" ERROR ", "IllegalArgumentException"));
    }

    @Test
    void failureOutsideControllersIsAGenericProblem() throws Exception {
        HttpResponse<String> response = send(request("/probe/me").header(FAIL_HEADER, "1"));

        assertProblem(response, 500, "INTERNAL_ERROR");
        assertThat(response.body())
                .contains("\"instance\":\"/probe/me\"")
                .doesNotContain("internal-filter-detail", "Exception", "trace", "java.");
    }

    @Test
    void authenticatedUserReachesTheHandlerWithoutASession() throws Exception {
        var result = mockMvc(securityFilterChain).perform(get("/probe/me").with(user("alice")))
                .andExpect(status().isOk())
                .andExpect(content().string("alice"))
                .andReturn();

        assertThat(result.getRequest().getSession(false)).isNull();
    }

    @Test
    void stateChangeNeedsNoCsrfToken() throws Exception {
        mockMvc(securityFilterChain).perform(post("/probe/change").with(user("alice")))
                .andExpect(status().isOk());

        assertThat(CHANGES).hasValue(1);
    }

    @Test
    void deniedOperationIsForbiddenAndChangesNothing() throws Exception {
        mockMvc(securityFilterChain).perform(post("/probe/forbidden-change").with(user("alice")))
                .andExpect(status().isForbidden())
                .andExpect(content().contentType("application/problem+json"))
                .andExpect(jsonPath("$.code").value("ACCESS_DENIED"))
                .andExpect(jsonPath("$.detail").value("Access is denied."))
                .andExpect(jsonPath("$.instance").value("/probe/forbidden-change"));

        assertThat(CHANGES).hasValue(0);
    }

    @Test
    void denialInTheFilterChainUsesTheSameFormat() throws Exception {
        Filter denying = (request, response, chain) -> {
            throw new AccessDeniedException("internal-denial-detail");
        };

        mockMvc(securityFilterChain, denying).perform(post("/probe/change").with(user("alice")))
                .andExpect(status().isForbidden())
                .andExpect(content().contentType("application/problem+json"))
                .andExpect(jsonPath("$.code").value("ACCESS_DENIED"))
                .andExpect(jsonPath("$.detail").value("Access is denied."))
                .andExpect(jsonPath("$.instance").value("/probe/change"));

        assertThat(CHANGES).hasValue(0);
    }

    private MockMvc mockMvc(Filter... filters) {
        return MockMvcBuilders.webAppContextSetup(context).addFilters(filters).build();
    }

    private static RequestPostProcessor user(String name) {
        return request -> {
            var securityContext = SecurityContextHolder.createEmptyContext();
            securityContext.setAuthentication(
                    UsernamePasswordAuthenticationToken.authenticated(name, null, List.of()));
            request.setAttribute(RequestAttributeSecurityContextRepository.DEFAULT_REQUEST_ATTR_NAME,
                    securityContext);
            return request;
        };
    }

    private HttpRequest.Builder request(String path) {
        return HttpRequest.newBuilder(URI.create("http://localhost:" + port + path));
    }

    private HttpResponse<String> send(HttpRequest.Builder request) throws Exception {
        return client.send(request.build(), HttpResponse.BodyHandlers.ofString());
    }

    private static void assertProblem(HttpResponse<String> response, int status, String code) {
        assertThat(response.statusCode()).isEqualTo(status);
        assertThat(response.headers().firstValue("Content-Type").orElse(""))
                .startsWith("application/problem+json");
        assertThat(response.body()).contains("\"status\":" + status, "\"code\":\"" + code + "\"");
    }
}
