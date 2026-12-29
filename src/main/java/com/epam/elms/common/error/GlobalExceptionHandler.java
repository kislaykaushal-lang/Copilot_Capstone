package com.epam.elms.common.error;

import jakarta.persistence.OptimisticLockException;
import jakarta.validation.ConstraintViolation;
import jakarta.validation.ConstraintViolationException;
import jakarta.validation.ElementKind;
import jakarta.validation.Path;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Stream;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.TypeMismatchException;
import org.springframework.context.MessageSourceResolvable;
import org.springframework.dao.ConcurrencyFailureException;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.ProblemDetail;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.core.AuthenticationException;
import org.springframework.validation.BindingResult;
import org.springframework.validation.FieldError;
import org.springframework.validation.method.ParameterErrors;
import org.springframework.validation.method.ParameterValidationResult;
import org.springframework.web.ErrorResponse;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.context.request.WebRequest;
import org.springframework.web.method.annotation.HandlerMethodValidationException;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.servlet.mvc.method.annotation.ResponseEntityExceptionHandler;

/**
 * Renders every MVC error as an RFC 9457 ProblemDetail with a catalog {@code code}.
 *
 * <p>Spring MVC's own exceptions keep their status; their text is replaced with catalog text so
 * that request values and type names are not echoed back.
 */
@RestControllerAdvice
class GlobalExceptionHandler extends ResponseEntityExceptionHandler {

    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    private static final String ERRORS_PROPERTY = "errors";
    private static final String INVALID_VALUE = "has an invalid value";
    private static final String WHOLE_REQUEST = "request";

    @ExceptionHandler(ApiException.class)
    ResponseEntity<Object> handleApiException(ApiException ex, WebRequest request) {
        return respond(ex, ex.errorCode(), request);
    }

    @ExceptionHandler(AuthenticationException.class)
    ResponseEntity<Object> handleAuthentication(AuthenticationException ex, WebRequest request) {
        return respond(ex, ErrorCode.AUTHENTICATION_FAILED, request);
    }

    @ExceptionHandler(AccessDeniedException.class)
    ResponseEntity<Object> handleAccessDenied(AccessDeniedException ex, WebRequest request) {
        return respond(ex, ErrorCode.ACCESS_DENIED, request);
    }

    @ExceptionHandler({ConcurrencyFailureException.class, OptimisticLockException.class})
    ResponseEntity<Object> handleConcurrentModification(Exception ex, WebRequest request) {
        return respond(ex, ErrorCode.CONCURRENT_MODIFICATION, request);
    }

    @ExceptionHandler(DataIntegrityViolationException.class)
    ResponseEntity<Object> handleDataIntegrity(DataIntegrityViolationException ex, WebRequest request) {
        log.warn("Data integrity violation", ex);
        return respond(ex, ErrorCode.CONFLICT, request);
    }

    /** Validation at a service boundary. */
    @ExceptionHandler(ConstraintViolationException.class)
    ResponseEntity<Object> handleConstraintViolation(ConstraintViolationException ex, WebRequest request) {
        Stream<FieldViolation> violations = ex.getConstraintViolations().stream()
                .map(GlobalExceptionHandler::toViolation);
        return handleExceptionInternal(ex, validationProblem(violations), new HttpHeaders(),
                ErrorCode.VALIDATION_FAILED.status(), request);
    }

    @ExceptionHandler(Exception.class)
    ResponseEntity<Object> handleUnexpected(Exception ex, WebRequest request) {
        if (ex instanceof ErrorResponse errorResponse) {
            return handleExceptionInternal(ex, null, errorResponse.getHeaders(),
                    errorResponse.getStatusCode(), request);
        }
        return respond(ex, ErrorCode.INTERNAL_ERROR, request);
    }

    @Override
    protected ResponseEntity<Object> handleMethodArgumentNotValid(MethodArgumentNotValidException ex,
            HttpHeaders headers, HttpStatusCode status, WebRequest request) {
        return handleExceptionInternal(ex, validationProblem(toViolations(ex.getBindingResult())),
                headers, status, request);
    }

    @Override
    protected ResponseEntity<Object> handleHandlerMethodValidationException(HandlerMethodValidationException ex,
            HttpHeaders headers, HttpStatusCode status, WebRequest request) {
        if (ex.isForReturnValue()) {
            return handleExceptionInternal(ex, null, headers, status, request);
        }
        Stream<FieldViolation> violations = ex.getParameterValidationResults().stream()
                .flatMap(GlobalExceptionHandler::toViolations);
        return handleExceptionInternal(ex, validationProblem(violations), headers, status, request);
    }

    @Override
    protected ResponseEntity<Object> handleHttpMessageNotReadable(HttpMessageNotReadableException ex,
            HttpHeaders headers, HttpStatusCode status, WebRequest request) {
        return handleExceptionInternal(ex, ErrorCode.MALFORMED_REQUEST.toProblemDetail(), headers, status,
                request);
    }

    @Override
    protected ResponseEntity<Object> handleTypeMismatch(TypeMismatchException ex, HttpHeaders headers,
            HttpStatusCode status, WebRequest request) {
        String field = ex instanceof MethodArgumentTypeMismatchException mismatch
                ? mismatch.getName()
                : ex.getPropertyName();
        ProblemDetail problem = ErrorCode.INVALID_REQUEST.toProblemDetail(status);
        if (field != null) {
            problem.setProperty(ERRORS_PROPERTY, List.of(new FieldViolation(field, INVALID_VALUE)));
        }
        return handleExceptionInternal(ex, problem, headers, status, request);
    }

    /** Every response passes through here, including the ones built by the superclass. */
    @Override
    protected ResponseEntity<Object> handleExceptionInternal(Exception ex, Object body, HttpHeaders headers,
            HttpStatusCode status, WebRequest request) {
        if (status.is5xxServerError()) {
            log.error("Request failed with status {}", status.value(), ex);
        } else {
            log.debug("Request rejected with status {}: {}", status.value(), ex.getClass().getName());
        }
        boolean fromCatalog = body instanceof ProblemDetail problem
                && problem.getProperties() != null
                && problem.getProperties().containsKey(ErrorCode.PROPERTY);
        Object safeBody = fromCatalog ? body : ErrorCode.forStatus(status).toProblemDetail(status);
        return super.handleExceptionInternal(ex, safeBody, headers, status, request);
    }

    private ResponseEntity<Object> respond(Exception ex, ErrorCode code, WebRequest request) {
        return handleExceptionInternal(ex, code.toProblemDetail(), new HttpHeaders(), code.status(), request);
    }

    private static ProblemDetail validationProblem(Stream<FieldViolation> violations) {
        ProblemDetail problem = ErrorCode.VALIDATION_FAILED.toProblemDetail();
        problem.setProperty(ERRORS_PROPERTY, violations
                .sorted(Comparator.comparing(FieldViolation::field).thenComparing(FieldViolation::message))
                .toList());
        return problem;
    }

    private static Stream<FieldViolation> toViolations(BindingResult result) {
        return Stream.concat(
                result.getFieldErrors().stream().map(GlobalExceptionHandler::toViolation),
                result.getGlobalErrors().stream()
                        .map(error -> new FieldViolation(WHOLE_REQUEST, error.getDefaultMessage())));
    }

    private static FieldViolation toViolation(FieldError error) {
        // A binding failure's default message names Java types and repeats the submitted value.
        return new FieldViolation(error.getField(),
                error.isBindingFailure() ? INVALID_VALUE : error.getDefaultMessage());
    }

    private static Stream<FieldViolation> toViolations(ParameterValidationResult result) {
        if (result instanceof ParameterErrors errors) {
            return toViolations((BindingResult) errors);
        }
        String parameter = result.getMethodParameter().getParameterName();
        return result.getResolvableErrors().stream()
                .map(MessageSourceResolvable::getDefaultMessage)
                .map(message -> new FieldViolation(parameter == null ? WHOLE_REQUEST : parameter, message));
    }

    private static FieldViolation toViolation(ConstraintViolation<?> violation) {
        return new FieldViolation(fieldName(violation.getPropertyPath()), violation.getMessage());
    }

    /** Drops the leading method and argument names that method validation puts in the path. */
    private static String fieldName(Path path) {
        String name = path.toString();
        if (path.iterator().next().getKind() == ElementKind.METHOD) {
            name = name.substring(name.indexOf('.') + 1);
            name = name.substring(name.indexOf('.') + 1);
        }
        return name;
    }
}
