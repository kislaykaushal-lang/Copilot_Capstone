package com.epam.elms.common.logging;

import ch.qos.logback.classic.pattern.MessageConverter;
import ch.qos.logback.classic.spi.ILoggingEvent;

/** Logback conversion word for the redacted message; registered in {@code logback-spring.xml}. */
public class RedactingMessageConverter extends MessageConverter {

    @Override
    public String convert(ILoggingEvent event) {
        return LogRedactor.redact(String.valueOf(super.convert(event)));
    }
}
