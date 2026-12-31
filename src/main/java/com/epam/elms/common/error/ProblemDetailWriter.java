package com.epam.elms.common.error;

import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.URI;
import java.net.URISyntaxException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.MediaType;
import org.springframework.http.ProblemDetail;
import tools.jackson.databind.json.JsonMapper;

/**
 * Writes a ProblemDetail straight to the response, for errors that do not come from a controller.
 *
 * <p>Returning one through Spring MVC is not an option for them: MVC fills a missing
 * {@code instance} from the request URI and fails if that is not a valid URI reference.
 */
public final class ProblemDetailWriter {

    private static final Logger log = LoggerFactory.getLogger(ProblemDetailWriter.class);

    private ProblemDetailWriter() {
    }

    /** The request URI becomes the {@code instance}, which is omitted if it cannot be parsed. */
    public static void write(JsonMapper jsonMapper, HttpServletResponse response, ProblemDetail problem,
            String requestUri) throws IOException {
        try {
            problem.setInstance(new URI(requestUri));
        } catch (URISyntaxException ex) {
            // The exception message repeats the client's input, so it is not logged.
            log.debug("Omitting the problem instance: the request URI cannot be parsed");
        }
        response.setStatus(problem.getStatus());
        response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE);
        jsonMapper.writeValue(response.getOutputStream(), problem);
    }
}
