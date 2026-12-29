package com.epam.elms.common.error;

import jakarta.servlet.RequestDispatcher;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.springframework.boot.webmvc.error.ErrorController;
import org.springframework.http.HttpStatus;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.databind.json.JsonMapper;

/**
 * Replaces Spring Boot's default error page for failures that never reach a controller, such as
 * exceptions thrown by filters or requests rejected by the security firewall.
 */
@RestController
class ProblemDetailErrorController implements ErrorController {

    private final JsonMapper jsonMapper;

    ProblemDetailErrorController(JsonMapper jsonMapper) {
        this.jsonMapper = jsonMapper;
    }

    @RequestMapping("${spring.web.error.path:/error}")
    void error(HttpServletRequest request, HttpServletResponse response) throws IOException {
        // No status means that /error was called directly rather than by an error dispatch.
        HttpStatusCode status = request.getAttribute(RequestDispatcher.ERROR_STATUS_CODE) instanceof Integer value
                ? HttpStatusCode.valueOf(value)
                : HttpStatus.NOT_FOUND;
        ProblemDetail problem = ErrorCode.forStatus(status).toProblemDetail(status);
        String requestUri = request.getAttribute(RequestDispatcher.ERROR_REQUEST_URI) instanceof String uri
                ? uri
                : request.getRequestURI();
        ProblemDetailWriter.write(jsonMapper, response, problem, requestUri);
    }
}
