package com.epam.elms.common.logging;

import java.util.List;
import java.util.regex.Pattern;

/**
 * Masks sensitive values in log messages. It recognizes labelled values only
 * ({@code password=...}, {@code "reason": "..."}); a value logged without its label cannot be
 * detected, so code must never log a credential or a leave reason on its own.
 *
 * <p>Free text has no reliable end, so everything after a sensitive label is masked.
 */
final class LogRedactor {

    private static final String REPLACEMENT = "$1[REDACTED]";

    private static final List<Pattern> PATTERNS = List.of(
            // Labelled values, including longer names such as passwordHash or leaveReason.
            Pattern.compile("(?is)((?:password|passwd|pwd|secret|token|authorization|credential|api[-_]?key"
                    + "|cookie|reason)[\\w-]*[\\\\\"']*\\s*[:=]\\s*).+"),
            // An HTTP credential quoted without its header name.
            Pattern.compile("(?i)(\\b(?:bearer|basic)\\s+)[\\w.~+/=-]{8,}"),
            // Framework messages that embed request values or exception messages.
            Pattern.compile("(?is)((?:rejected value|threw exception) \\[).+"));

    private LogRedactor() {
    }

    static String redact(String message) {
        String redacted = message;
        for (Pattern pattern : PATTERNS) {
            redacted = pattern.matcher(redacted).replaceAll(REPLACEMENT);
        }
        return redacted;
    }
}
