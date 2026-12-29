package com.epam.elms.common.security;

import java.util.Optional;
import org.springframework.security.authentication.AuthenticationCredentialsNotFoundException;

/**
 * The caller of the current request. Services depend on this instead of the security framework.
 *
 * <p>Whoever establishes the authentication is responsible for refusing inactive, locked or
 * expired users.
 */
public interface AuthenticatedContext {

    /** Empty when nobody is authenticated; an anonymous caller counts as nobody. */
    Optional<String> currentUsername();

    /** For operations that need a caller; reported to the client as a 401 when there is none. */
    default String requireUsername() {
        return currentUsername()
                .orElseThrow(() -> new AuthenticationCredentialsNotFoundException("No authenticated user"));
    }
}
