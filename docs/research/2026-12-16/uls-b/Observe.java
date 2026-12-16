package org.apache.commons.csv;

import java.io.*;

class Observe {
    static final String BAD = "a,\"b";
    static final CSVFormat FORMAT = CSVFormat.Builder.create().setLenientEof(false).build();

    static class Broken extends StringReader {
        Broken() { super(BAD); }
        @Override public int read(char[] dst, int off, int len) throws IOException {
            throw new IOException("reader failed");
        }
    }

    static void parse(Reader reader) throws IOException {
        try (CSVParser parser = CSVParser.parse(reader, FORMAT)) {
            System.out.println("before line " + parser.getCurrentLineNumber());
            try {
                System.out.println("record " + parser.nextRecord().get(1));
            } catch (IOException error) {
                System.out.println(error);
            }
            System.out.println("after line " + parser.getCurrentLineNumber());
        }
    }

    public static void main(String[] args) throws IOException {
        try (Lexer lexer = new Lexer(FORMAT, new ExtendedBufferedReader(new StringReader(BAD)))) {
            System.out.println("first " + lexer.nextToken(new Token()).content);
            System.out.println("before position " + lexer.getCharacterPosition());
            try {
                lexer.nextToken(new Token());
            } catch (IOException error) {
                System.out.println(error);
            }
            System.out.println("after position " + lexer.getCharacterPosition());
        }
        parse(new StringReader(BAD + "\""));
        parse(new StringReader(BAD));
        if (args[0].equals("challenge")) parse(new Broken());
    }
}
