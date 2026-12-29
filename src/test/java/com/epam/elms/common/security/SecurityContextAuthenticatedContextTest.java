package com.epam.elms.common.security;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.List;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.security.authentication.AnonymousAuthenticationToken;
import org.springframework.security.authentication.AuthenticationCredentialsNotFoundException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.authority.AuthorityUtils;
import org.springframework.security.core.context.SecurityContextHolder;

class SecurityContextAuthenticatedContextTest {

    private final AuthenticatedContext context = new SecurityContextAuthenticatedContext();

    @AfterEach
    void clear() {
        SecurityContextHolder.clearContext();
    }

    @Test
    void noAuthenticationMeansNoUser() {
        assertNoUser();
    }

    @Test
    void anonymousCallerIsNotAUser() {
        authenticate(new AnonymousAuthenticationToken(
                "key", "anonymousUser", AuthorityUtils.createAuthorityList("ROLE_ANONYMOUS")));

        assertNoUser();
    }

    @Test
    void unverifiedCredentialsAreNotAUser() {
        authenticate(UsernamePasswordAuthenticationToken.unauthenticated("alice", "x"));

        assertNoUser();
    }

    @Test
    void authenticatedUserIsReturned() {
        authenticate(UsernamePasswordAuthenticationToken.authenticated("alice", null, List.of()));

        assertThat(context.currentUsername()).contains("alice");
        assertThat(context.requireUsername()).isEqualTo("alice");
    }

    private void assertNoUser() {
        assertThat(context.currentUsername()).isEmpty();
        assertThatThrownBy(context::requireUsername)
                .isInstanceOf(AuthenticationCredentialsNotFoundException.class);
    }

    private static void authenticate(Authentication authentication) {
        SecurityContextHolder.getContext().setAuthentication(authentication);
    }
}
