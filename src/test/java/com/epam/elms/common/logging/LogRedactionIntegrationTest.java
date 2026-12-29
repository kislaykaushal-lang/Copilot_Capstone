package com.epam.elms.common.logging;

import static org.assertj.core.api.Assertions.assertThat;

import java.sql.SQLException;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;

/** Checks the shipped {@code logback-spring.xml} through the real logging system. */
@SpringBootTest
@ExtendWith(OutputCaptureExtension.class)
class LogRedactionIntegrationTest {

    private static final Logger log = LoggerFactory.getLogger(LogRedactionIntegrationTest.class);

    private record Application(String type, String reason) {
    }

    @Test
    void redactsCredentialsAndLeaveReasonsInMessagesAndArguments(CapturedOutput output) {
        log.info("Sign-in password={}", "pw-4711");
        log.warn("Applying {}", new Application("SICK", "knee surgery"));

        assertThat(output)
                .contains("Sign-in password=[REDACTED]")
                .contains("Applying Application[type=SICK, reason=[REDACTED]")
                .doesNotContain("pw-4711", "knee surgery");
    }

    @Test
    void stackTracesKeepTypesAndFramesButNoExceptionMessages(CapturedOutput output) {
        SQLException cause = new SQLException("Value too long for column: 'knee surgery'");
        IllegalStateException failure = new IllegalStateException("could not save pw-4711", cause);
        failure.addSuppressed(new IllegalArgumentException("suppressed oncology visit"));

        log.error("Save failed", failure);

        assertThat(output)
                .contains("Save failed")
                .contains("java.lang.IllegalStateException")
                .contains("Caused by: java.sql.SQLException")
                .contains("Suppressed: java.lang.IllegalArgumentException")
                .contains("at com.epam.elms.common.logging.LogRedactionIntegrationTest")
                .doesNotContain("knee surgery", "pw-4711", "oncology visit");
    }

    @ParameterizedTest
    @ValueSource(strings = {
        "org.hibernate.orm.jdbc.batch",
        "org.hibernate.orm.jdbc.bind",
        "org.hibernate.orm.jdbc.extract",
        "org.hibernate.orm.jdbc.error",
        "org.hibernate.orm.jdbc.warn"
    })
    void loggersThatPrintDatabaseValuesAreOff(String name) {
        assertThat(LoggerFactory.getLogger(name).isErrorEnabled()).isFalse();
    }
}
