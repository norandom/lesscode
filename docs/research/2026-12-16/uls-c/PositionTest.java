package org.apache.commons.csv;

import java.io.IOException;
import java.io.StringReader;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class PositionTest {
    @Test void strictEofAdvancesPosition() throws Exception {
        CSVFormat format = CSVFormat.Builder.create().setLenientEof(false).build();
        try (Lexer lexer = new Lexer(format, new ExtendedBufferedReader(new StringReader("a,\"b")))) {
            lexer.nextToken(new Token());
            assertEquals(2, lexer.getCharacterPosition());
            IOException ex = assertThrows(IOException.class, () -> lexer.nextToken(new Token()));
            assertTrue(ex.getMessage().contains("EOF reached"));
            assertEquals(5, lexer.getCharacterPosition());
        }
    }
}
