package com.epam.elms.common.error;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.EnumSource;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.ProblemDetail;

class ErrorCodeTest {

    @ParameterizedTest
    @EnumSource(ErrorCode.class)
    void everyCodeBuildsAProblemWithItsStatusAndCode(ErrorCode code) {
        ProblemDetail problem = code.toProblemDetail();

        assertThat(problem.getStatus()).isEqualTo(code.status().value());
        assertThat(problem.getDetail()).isNotBlank();
        assertThat(problem.getProperties()).containsEntry("code", code.name());
    }

    @ParameterizedTest
    @CsvSource({
        "400, INVALID_REQUEST",
        "401, AUTHENTICATION_FAILED",
        "403, ACCESS_DENIED",
        "404, RESOURCE_NOT_FOUND",
        "405, METHOD_NOT_ALLOWED",
        "406, NOT_ACCEPTABLE",
        "409, CONFLICT",
        "413, INVALID_REQUEST",
        "415, UNSUPPORTED_MEDIA_TYPE",
        "422, BUSINESS_RULE_VIOLATION",
        "500, INTERNAL_ERROR",
        "503, INTERNAL_ERROR"
    })
    void mapsFrameworkStatusToACode(int status, ErrorCode expected) {
        assertThat(ErrorCode.forStatus(HttpStatusCode.valueOf(status))).isEqualTo(expected);
    }

    @Test
    void apiExceptionCarriesItsCode() {
        assertThat(new ApiException(ErrorCode.CONFLICT).errorCode()).isEqualTo(ErrorCode.CONFLICT);
    }
}
