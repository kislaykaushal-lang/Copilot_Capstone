package com.epam.elms.common.error;

/** One entry of the {@code errors} property. The rejected value is deliberately not included. */
public record FieldViolation(String field, String message) {
}
