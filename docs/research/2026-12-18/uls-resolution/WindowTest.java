package org.apache.commons.collections4.queue;

import java.util.ArrayList;
import java.util.Arrays;
import org.junit.jupiter.api.Test;

class WindowTest {
    @Test void boundedIteration() {
        var queue = new CircularFifoQueue<>(Arrays.asList("A", "B", "C"));
        String result = "ok";
        try {
            queue.add("D");
        } catch (RuntimeException error) {
            result = error.getClass().getName();
        }
        var values = new ArrayList<String>();
        var iterator = queue.iterator();
        while (values.size() < 6 && iterator.hasNext()) values.add(iterator.next());
        System.out.println("WINDOW " + result + " " + values + " more=" + iterator.hasNext());
    }
}
