package com.epam.elms.common.logging;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class LogRedactorTest {

    private static final String SECRET = "s3cr3t-Value";

    @ParameterizedTest
    @ValueSource(strings = {
        "password=s3cr3t-Value",
        "PASSWORD : s3cr3t-Value",
        "passwordHash=s3cr3t-Value",
        "{\"password\":\"s3cr3t-Value\"}",
        "{\\\"password\\\":\\\"s3cr3t-Value\\\"}",
        "pwd=s3cr3t-Value",
        "client_secret=s3cr3t-Value",
        "accessToken='s3cr3t-Value'",
        "Authorization: Bearer s3cr3t-Value",
        "sent Bearer s3cr3t-Value to client",
        "credentials=[alice, s3cr3t-Value]",
        "api-key: s3cr3t-Value",
        "Cookie: id=s3cr3t-Value",
        "LeaveRequest[type=SICK, reason=flu, then s3cr3t-Value]",
        "{\"leaveReason\": \"private\\nsecond line s3cr3t-Value\"}",
        "reason=first line\nsecond line s3cr3t-Value",
        "Field error on field 'x': rejected value [s3cr3t-Value]",
        "Servlet.service() threw exception [Request failed: s3cr3t-Value] with root cause"
    })
    void masksSensitiveValues(String message) {
        assertThat(LogRedactor.redact(message)).doesNotContain(SECRET).contains("[REDACTED]");
    }

    @ParameterizedTest
    @ValueSource(strings = {
        "Started ElmsApplication in 2.1 seconds",
        "Request rejected with status 401",
        "Employee 42 updated by user 7",
        ""
    })
    void leavesOtherMessagesUnchanged(String message) {
        assertThat(LogRedactor.redact(message)).isEqualTo(message);
    }
}
