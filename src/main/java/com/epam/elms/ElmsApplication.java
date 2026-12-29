package com.epam.elms;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.security.autoconfigure.UserDetailsServiceAutoConfiguration;

/**
 * Application entry point.
 *
 * <p>The default in-memory user is excluded so that no generated or configured password exists.
 */
@SpringBootApplication(exclude = UserDetailsServiceAutoConfiguration.class)
public class ElmsApplication {

    public static void main(String[] args) {
        SpringApplication.run(ElmsApplication.class, args);
    }
}
