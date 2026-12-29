package com.epam.elms.common.time;

import static org.assertj.core.api.Assertions.assertThat;

import jakarta.validation.Validator;
import jakarta.validation.constraints.PastOrPresent;
import java.time.Clock;
import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneId;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;
import org.springframework.boot.autoconfigure.AutoConfigurations;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;
import org.springframework.boot.validation.autoconfigure.ValidationAutoConfiguration;

class ClockConfigurationTest {

    private final ApplicationContextRunner runner = new ApplicationContextRunner()
            .withConfiguration(AutoConfigurations.of(ValidationAutoConfiguration.class))
            .withUserConfiguration(ClockConfiguration.class);

    private record Joining(@PastOrPresent LocalDate date) {
    }

    @Test
    void clockDefaultsToUtc() {
        runner.run(context -> assertThat(context.getBean(Clock.class).getZone()).isEqualTo(ZoneId.of("UTC")));
    }

    @Test
    void clockZoneIsConfigurable() {
        runner.withPropertyValues("elms.time-zone=Asia/Kolkata")
                .run(context -> assertThat(context.getBean(Clock.class).getZone())
                        .isEqualTo(ZoneId.of("Asia/Kolkata")));
    }

    @Test
    void invalidTimeZoneStopsStartup() {
        runner.withPropertyValues("elms.time-zone=Nowhere/City")
                .run(context -> assertThat(context).hasFailed());
    }

    @Test
    void primaryClockReplacesSystemClockForDateConstraints() {
        Clock fixed = Clock.fixed(Instant.parse("2000-01-15T12:00:00Z"), ZoneOffset.UTC);

        runner.withBean("fixedClock", Clock.class, () -> fixed, definition -> definition.setPrimary(true))
                .run(context -> {
                    assertThat(context.getBean(Clock.class)).isSameAs(fixed);
                    Validator validator = context.getBean(Validator.class);
                    assertThat(validator.validate(new Joining(LocalDate.of(2000, 1, 15)))).isEmpty();
                    assertThat(validator.validate(new Joining(LocalDate.of(2000, 1, 16)))).hasSize(1);
                });
    }
}
