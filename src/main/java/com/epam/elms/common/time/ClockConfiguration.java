package com.epam.elms.common.time;

import java.time.Clock;
import java.time.ZoneId;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.validation.autoconfigure.ValidationConfigurationCustomizer;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * The single source of "now". Date logic must inject {@link Clock} instead of reading the system
 * time, so that tests can fix it (register a {@code @Primary} {@code Clock} bean).
 */
@Configuration(proxyBeanMethods = false)
class ClockConfiguration {

    @Bean
    Clock clock(@Value("${elms.time-zone:UTC}") ZoneId timeZone) {
        return Clock.system(timeZone);
    }

    /** Makes date constraints such as {@code @PastOrPresent} use the same clock. */
    @Bean
    ValidationConfigurationCustomizer validationClockCustomizer(Clock clock) {
        return configuration -> configuration.clockProvider(() -> clock);
    }
}
