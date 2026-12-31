package com.epam.elms.common.error;

import org.springframework.http.HttpStatus;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.ProblemDetail;

/**
 * The only catalog of API error codes. Each code fixes the HTTP status and the client-facing text,
 * so responses never carry exception messages. Feature tasks add their own codes here.
 */
public enum ErrorCode {

    INVALID_REQUEST(HttpStatus.BAD_REQUEST, "The request is invalid."),
    VALIDATION_FAILED(HttpStatus.BAD_REQUEST, "One or more fields are invalid."),
    MALFORMED_REQUEST(HttpStatus.BAD_REQUEST, "The request body is missing or malformed."),
    AUTHENTICATION_FAILED(HttpStatus.UNAUTHORIZED, "Authentication is required or has failed."),
    ACCESS_DENIED(HttpStatus.FORBIDDEN, "Access is denied."),
    RESOURCE_NOT_FOUND(HttpStatus.NOT_FOUND, "The requested resource was not found."),
    METHOD_NOT_ALLOWED(HttpStatus.METHOD_NOT_ALLOWED, "The request method is not supported."),
    NOT_ACCEPTABLE(HttpStatus.NOT_ACCEPTABLE, "The requested response format is not supported."),
    CONFLICT(HttpStatus.CONFLICT, "The request conflicts with the current data."),
    CONCURRENT_MODIFICATION(HttpStatus.CONFLICT,
            "The data was changed by another request. Reload it and try again."),
    UNSUPPORTED_MEDIA_TYPE(HttpStatus.UNSUPPORTED_MEDIA_TYPE,
            "The request content type is not supported."),
    BUSINESS_RULE_VIOLATION(HttpStatus.UNPROCESSABLE_CONTENT,
            "The request violates a business rule."),
    INTERNAL_ERROR(HttpStatus.INTERNAL_SERVER_ERROR, "An unexpected error occurred.");

    /** Name of the ProblemDetail property that carries the code. */
    public static final String PROPERTY = "code";

    private final HttpStatus status;
    private final String detail;

    ErrorCode(HttpStatus status, String detail) {
        this.status = status;
        this.detail = detail;
    }

    public HttpStatus status() {
        return status;
    }

    public ProblemDetail toProblemDetail() {
        return toProblemDetail(status);
    }

    /** Keeps the given status, for framework errors whose status has no code of its own. */
    ProblemDetail toProblemDetail(HttpStatusCode actualStatus) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(actualStatus, detail);
        problem.setProperty(PROPERTY, name());
        return problem;
    }

    /** The general code for a status raised by the framework or the servlet container. */
    static ErrorCode forStatus(HttpStatusCode status) {
        return switch (status.value()) {
            case 401 -> AUTHENTICATION_FAILED;
            case 403 -> ACCESS_DENIED;
            case 404 -> RESOURCE_NOT_FOUND;
            case 405 -> METHOD_NOT_ALLOWED;
            case 406 -> NOT_ACCEPTABLE;
            case 409 -> CONFLICT;
            case 415 -> UNSUPPORTED_MEDIA_TYPE;
            case 422 -> BUSINESS_RULE_VIOLATION;
            default -> status.is4xxClientError() ? INVALID_REQUEST : INTERNAL_ERROR;
        };
    }
}
