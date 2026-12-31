package com.epam.elms.common.logging;

import ch.qos.logback.classic.pattern.ThrowableProxyConverter;
import ch.qos.logback.classic.spi.IThrowableProxy;
import ch.qos.logback.classic.spi.StackTraceElementProxy;
import ch.qos.logback.core.CoreConstants;

/**
 * Prints stack traces with exception types and frames but without exception messages. Messages
 * (SQL errors in particular) can quote submitted values with no label to recognize them by.
 */
public class MessageOmittingThrowableConverter extends ThrowableProxyConverter {

    @Override
    protected String throwableProxyToString(IThrowableProxy throwable) {
        StringBuilder out = new StringBuilder();
        append(out, throwable, "", "");
        return out.toString();
    }

    private static void append(StringBuilder out, IThrowableProxy throwable, String caption, String indent) {
        line(out, indent + caption + throwable.getClassName());
        StackTraceElementProxy[] frames = throwable.getStackTraceElementProxyArray();
        int common = throwable.getCommonFrames();
        for (int i = 0; i < frames.length - common; i++) {
            line(out, indent + '\t' + frames[i].getSTEAsString());
        }
        if (common > 0) {
            line(out, indent + "\t... " + common + " common frames omitted");
        }
        for (IThrowableProxy suppressed : throwable.getSuppressed()) {
            append(out, suppressed, "Suppressed: ", indent + '\t');
        }
        if (throwable.getCause() != null) {
            append(out, throwable.getCause(), "Caused by: ", indent);
        }
    }

    private static void line(StringBuilder out, String text) {
        out.append(text).append(CoreConstants.LINE_SEPARATOR);
    }
}
