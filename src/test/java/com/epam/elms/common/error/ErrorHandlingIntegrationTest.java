package com.epam.elms.common.error;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import jakarta.persistence.OptimisticLockException;
import jakarta.servlet.Filter;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import java.io.UnsupportedEncodingException;
import java.time.LocalDate;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.springframework.context.annotation.Import;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.dao.OptimisticLockingFailureException;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.authentication.BadCredentialsException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.context.RequestAttributeSecurityContextRepository;
import org.springframework.stereotype.Service;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.ResultActions;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import org.springframework.validation.Errors;
import org.springframework.validation.Validator;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.WebDataBinder;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.InitBinder;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.context.WebApplicationContext;
import org.springframework.web.server.ResponseStatusException;

@SpringBootTest
@ExtendWith(OutputCaptureExtension.class)
@Import({ErrorHandlingIntegrationTest.ProbeController.class, ErrorHandlingIntegrationTest.ProbeService.class})
class ErrorHandlingIntegrationTest {

    private static final String SECRET = "hunter2-very-private";

    record Item(@NotBlank String name, @Min(1) int quantity) {
    }

    record Search(LocalDate from) {
    }

    record Range(int low, int high) {
    }

    @Validated
    @Service
    static class ProbeService {
        void create(@Valid Item item) {
        }

        void find(@Min(1) int id) {
        }
    }

    @RestController
    static class ProbeController {

        private final ProbeService service;

        ProbeController(ProbeService service) {
            this.service = service;
        }

        @InitBinder("range")
        void rangeRules(WebDataBinder binder) {
            binder.addValidators(new Validator() {
                @Override
                public boolean supports(Class<?> type) {
                    return type == Range.class;
                }

                @Override
                public void validate(Object target, Errors errors) {
                    errors.reject("range", "low must not exceed high");
                }
            });
        }

        @PostMapping(path = "/probe/items", consumes = MediaType.APPLICATION_JSON_VALUE)
        void createItem(@Valid @RequestBody Item item) {
        }

        @GetMapping("/probe/items/{id}")
        Item item(@PathVariable long id) {
            return new Item("item", 1);
        }

        @GetMapping("/probe/limit")
        void limit(@RequestParam @Min(1) int limit) {
        }

        @GetMapping("/probe/search")
        void search(@Valid @ModelAttribute Search search) {
        }

        @GetMapping("/probe/range")
        void range(@Valid @ModelAttribute("range") Range range) {
        }

        @GetMapping("/probe/service/item")
        void serviceItem() {
            service.create(new Item(" ", 0));
        }

        @GetMapping("/probe/service/id")
        void serviceId() {
            service.find(0);
        }

        @GetMapping("/probe/fail/{kind}")
        void fail(@PathVariable String kind) {
            String internal = "SELECT * FROM employee WHERE password='" + SECRET + "'";
            throw switch (kind) {
                case "not-found" -> new ApiException(ErrorCode.RESOURCE_NOT_FOUND);
                case "conflict" -> new ApiException(ErrorCode.CONFLICT);
                case "rule" -> new ApiException(ErrorCode.BUSINESS_RULE_VIOLATION);
                case "optimistic" -> new OptimisticLockingFailureException(internal);
                case "jpa-optimistic" -> new OptimisticLockException(internal);
                case "integrity" -> new DataIntegrityViolationException(internal);
                case "authentication" -> new BadCredentialsException(internal);
                case "denied" -> new AccessDeniedException(internal);
                case "status" -> new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE, internal);
                default -> new IllegalStateException(internal);
            };
        }
    }

    @Autowired
    private WebApplicationContext context;

    @Autowired
    @Qualifier("springSecurityFilterChain")
    private Filter securityFilterChain;

    private MockMvc mvc;

    @BeforeEach
    void authenticateEveryRequest() {
        mvc = MockMvcBuilders.webAppContextSetup(context)
                .addFilters(securityFilterChain)
                .defaultRequest(get("/").with(request -> {
                    var securityContext = SecurityContextHolder.createEmptyContext();
                    securityContext.setAuthentication(
                            UsernamePasswordAuthenticationToken.authenticated("tester", null, List.of()));
                    request.setAttribute(RequestAttributeSecurityContextRepository.DEFAULT_REQUEST_ATTR_NAME,
                            securityContext);
                    return request;
                }))
                .build();
    }

    @Test
    void invalidBodyListsEveryFieldWithoutRejectedValues() throws Exception {
        ResultActions result = mvc.perform(post("/probe/items")
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"name\":\"\",\"quantity\":-987}"));

        expectProblem(result, 400, "VALIDATION_FAILED")
                .andExpect(jsonPath("$.instance").value("/probe/items"))
                .andExpect(jsonPath("$.errors.length()").value(2))
                .andExpect(jsonPath("$.errors[0].field").value("name"))
                .andExpect(jsonPath("$.errors[0].message").value("must not be blank"))
                .andExpect(jsonPath("$.errors[1].field").value("quantity"));
        assertThat(body(result)).doesNotContain("-987");
    }

    @ParameterizedTest
    @CsvSource(delimiter = '|', value = {
        "{\"name\":",
        "{\"name\":\"a\",\"quantity\":\"hunter2-very-private\"}",
        "''"
    })
    void unreadableBodyIsMalformed(String json) throws Exception {
        ResultActions result = mvc.perform(post("/probe/items")
                .contentType(MediaType.APPLICATION_JSON)
                .content(json));

        expectProblem(result, 400, "MALFORMED_REQUEST");
        assertThat(body(result)).doesNotContain(SECRET, "Item", "Exception");
    }

    @Test
    void wrongPathVariableTypeNamesTheFieldOnly() throws Exception {
        ResultActions result = mvc.perform(get("/probe/items/{id}", SECRET));

        expectProblem(result, 400, "INVALID_REQUEST")
                .andExpect(jsonPath("$.errors[0].field").value("id"))
                .andExpect(jsonPath("$.errors[0].message").value("has an invalid value"));
        // The value is part of the requested path, so it may only appear as "instance".
        assertThat(body(result).replace("/probe/items/" + SECRET, "")).doesNotContain(SECRET, "long");
    }

    @Test
    void constraintOnRequestParameterIsAFieldError() throws Exception {
        expectProblem(mvc.perform(get("/probe/limit").param("limit", "0")), 400, "VALIDATION_FAILED")
                .andExpect(jsonPath("$.errors[0].field").value("limit"));
    }

    @Test
    void missingRequestParameterIsInvalid() throws Exception {
        expectProblem(mvc.perform(get("/probe/limit")), 400, "INVALID_REQUEST");
    }

    @Test
    void bindingFailureDoesNotExposeTypesOrValues() throws Exception {
        ResultActions result = mvc.perform(get("/probe/search").param("from", SECRET));

        expectProblem(result, 400, "VALIDATION_FAILED")
                .andExpect(jsonPath("$.errors[0].field").value("from"))
                .andExpect(jsonPath("$.errors[0].message").value("has an invalid value"));
        assertThat(body(result)).doesNotContain(SECRET, "java.", "LocalDate");
    }

    @Test
    void objectLevelErrorIsReportedAgainstTheRequest() throws Exception {
        expectProblem(mvc.perform(get("/probe/range").param("low", "2").param("high", "1")),
                400, "VALIDATION_FAILED")
                .andExpect(jsonPath("$.errors[0].field").value("request"))
                .andExpect(jsonPath("$.errors[0].message").value("low must not exceed high"));
    }

    @Test
    void serviceBoundaryViolationHidesMethodAndArgumentNames() throws Exception {
        expectProblem(mvc.perform(get("/probe/service/item")), 400, "VALIDATION_FAILED")
                .andExpect(jsonPath("$.errors[0].field").value("name"))
                .andExpect(jsonPath("$.errors[1].field").value("quantity"));
        expectProblem(mvc.perform(get("/probe/service/id")), 400, "VALIDATION_FAILED")
                .andExpect(jsonPath("$.errors[0].field").value("id"));
    }

    @ParameterizedTest
    @CsvSource({
        "authentication, 401, AUTHENTICATION_FAILED",
        "denied, 403, ACCESS_DENIED",
        "not-found, 404, RESOURCE_NOT_FOUND",
        "conflict, 409, CONFLICT",
        "integrity, 409, CONFLICT",
        "optimistic, 409, CONCURRENT_MODIFICATION",
        "jpa-optimistic, 409, CONCURRENT_MODIFICATION",
        "rule, 422, BUSINESS_RULE_VIOLATION",
        "internal, 500, INTERNAL_ERROR",
        "status, 503, INTERNAL_ERROR"
    })
    void exceptionsMapToStatusAndCodeWithoutInternalDetails(String kind, int status, String code,
            CapturedOutput output) throws Exception {
        ResultActions result = mvc.perform(get("/probe/fail/{kind}", kind));

        expectProblem(result, status, code);
        assertThat(body(result)).doesNotContain(SECRET, "SELECT", "Exception", "java.", "com.epam", "\tat ");
        assertThat(output).doesNotContain(SECRET);
    }

    @Test
    void unexpectedErrorIsLoggedWithTypeAndStackButNoMessage(CapturedOutput output) throws Exception {
        mvc.perform(get("/probe/fail/internal")).andExpect(status().isInternalServerError());

        assertThat(output)
                .contains("Request failed with status 500")
                .contains("java.lang.IllegalStateException")
                .contains("at com.epam.elms.common.error.")
                .doesNotContain(SECRET, "SELECT * FROM");
    }

    @Test
    void unknownPathIsNotFound() throws Exception {
        expectProblem(mvc.perform(get("/probe/nothing-here")), 404, "RESOURCE_NOT_FOUND");
    }

    @Test
    void unsupportedMethodKeepsStatusAndAllowHeader() throws Exception {
        expectProblem(mvc.perform(delete("/probe/items")), 405, "METHOD_NOT_ALLOWED")
                .andExpect(header().string("Allow", "POST"));
    }

    @Test
    void unsupportedContentTypeKeepsStatus() throws Exception {
        expectProblem(mvc.perform(post("/probe/items").contentType(MediaType.TEXT_PLAIN).content("x")),
                415, "UNSUPPORTED_MEDIA_TYPE");
    }

    @Test
    void unacceptableResponseTypeKeepsStatus() throws Exception {
        expectProblem(mvc.perform(get("/probe/items/1").accept(MediaType.APPLICATION_XML)),
                406, "NOT_ACCEPTABLE");
    }

    private static ResultActions expectProblem(ResultActions result, int status, String code) throws Exception {
        return result
                .andExpect(status().is(status))
                .andExpect(content().contentType(MediaType.APPLICATION_PROBLEM_JSON))
                .andExpect(jsonPath("$.status").value(status))
                .andExpect(jsonPath("$.code").value(code))
                .andExpect(jsonPath("$.title").isNotEmpty())
                .andExpect(jsonPath("$.detail").isNotEmpty());
    }

    private static String body(ResultActions result) throws UnsupportedEncodingException {
        return result.andReturn().getResponse().getContentAsString();
    }
}
