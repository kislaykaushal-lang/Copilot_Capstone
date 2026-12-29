package com.epam.elms.common.security;

import com.epam.elms.common.error.ErrorCode;
import com.epam.elms.common.error.ProblemDetailWriter;
import jakarta.servlet.DispatcherType;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.SecurityFilterChain;
import tools.jackson.databind.json.JsonMapper;

/**
 * Deny-by-default, stateless security. No way to authenticate is configured yet: the login
 * mechanism, credentials and roles belong to the authentication task.
 */
@Configuration(proxyBeanMethods = false)
@EnableWebSecurity
@EnableMethodSecurity
class SecurityConfiguration {

    @Bean
    SecurityFilterChain apiSecurityFilterChain(HttpSecurity http, JsonMapper jsonMapper) throws Exception {
        return http
                .authorizeHttpRequests(requests -> requests
                        // Lets the container's error dispatch keep its status; /error itself
                        // still requires authentication when requested directly.
                        .dispatcherTypeMatchers(DispatcherType.ERROR).permitAll()
                        .anyRequest().authenticated())
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                // CSRF relies on credentials a browser attaches by itself (cookies, sessions,
                // cached Basic credentials). None are accepted; revisit if that ever changes.
                .csrf(AbstractHttpConfigurer::disable)
                .logout(AbstractHttpConfigurer::disable)
                .requestCache(AbstractHttpConfigurer::disable)
                .exceptionHandling(errors -> errors
                        .authenticationEntryPoint((request, response, exception) ->
                                write(jsonMapper, request, response, ErrorCode.AUTHENTICATION_FAILED))
                        .accessDeniedHandler((request, response, exception) ->
                                write(jsonMapper, request, response, ErrorCode.ACCESS_DENIED)))
                .build();
    }

    private static void write(JsonMapper jsonMapper, HttpServletRequest request, HttpServletResponse response,
            ErrorCode code) throws IOException {
        ProblemDetailWriter.write(jsonMapper, response, code.toProblemDetail(), request.getRequestURI());
    }
}
