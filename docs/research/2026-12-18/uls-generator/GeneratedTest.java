/*
 * Licensed to the Apache Software Foundation (ASF) under one or more
 * contributor license agreements.  See the NOTICE file distributed with
 * this work for additional information regarding copyright ownership.
 * The ASF licenses this file to You under the Apache License, Version 2.0
 * (the "License"); you may not use this file except in compliance with
 * the License.  You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */
// Trial adaptation of the circular test for Jupiter
package org.apache.commons.collections4.queue;
import java.util.*;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class CircularFifoQueueTest<E> {
    @Test
    public void testCircularFifoQueueCircular() {
        final List<E> list = new ArrayList<>();
        list.add((E) "A");
        list.add((E) "B");
        list.add((E) "C");
        final Queue<E> queue = new CircularFifoQueue<>(list);

        assertEquals(true, queue.contains("A"));
        assertEquals(true, queue.contains("B"));
        assertEquals(true, queue.contains("C"));

        queue.add((E) "D");

        assertEquals(false, queue.contains("A"));
        assertEquals(true, queue.contains("B"));
        assertEquals(true, queue.contains("C"));
        assertEquals(true, queue.contains("D"));

        assertEquals("B", queue.peek());
        assertEquals("B", queue.remove());
        assertEquals("C", queue.remove());
        assertEquals("D", queue.remove());
    }
}

class AmplifiedTest { @Test public <E> void amplified(){ String __uls = "";
{
    final List<E> list = new ArrayList<>();
    list.add((E) "A");
    list.add((E) "B");
    list.add((E) "C");
    final Queue<E> queue = new CircularFifoQueue<>(list);
try {queue.add((E) "D");__uls+="ok/";}catch(java.lang.RuntimeException __err){__uls+=__err.getClass().getName()+"/";}if(!__uls.substring(__uls.lastIndexOf("|")+1).equals("ok/"))throw new java.lang.AssertionError("operation outcome differs in case 0");
__uls+=java.lang.String.valueOf(queue.contains("A"))+"|";
}
{
    final List<E> list = new ArrayList<>();
    list.add((E) "A");
    list.add((E) "B");
    list.add((E) "C");
    final Queue<E> queue = new CircularFifoQueue<>(list);
try {queue.add((E) "D");queue.add((E) "D");__uls+="ok/";}catch(java.lang.RuntimeException __err){__uls+=__err.getClass().getName()+"/";}if(!__uls.substring(__uls.lastIndexOf("|")+1).equals("ok/"))throw new java.lang.AssertionError("operation outcome differs in case 1");
__uls+=java.lang.String.valueOf(queue.contains("A"))+"|";
}
{
    final List<E> list = new ArrayList<>();
    list.add((E) "A");
    list.add((E) "B");
    list.add((E) "C");
    final Queue<E> queue = new CircularFifoQueue<>(list);
try {queue.add((E) null);__uls+="ok/";}catch(java.lang.RuntimeException __err){__uls+=__err.getClass().getName()+"/";}if(!__uls.substring(__uls.lastIndexOf("|")+1).equals("java.lang.NullPointerException/"))throw new java.lang.AssertionError("operation outcome differs in case 2");
__uls+=java.lang.String.valueOf(queue.contains("A"))+"|";
}
{
    final List<E> list = new ArrayList<>();
    list.add((E) "A");
    list.add((E) "B");
    list.add((E) "C");
    final Queue<E> queue = new CircularFifoQueue<>(list);
try {queue.add((E) "");__uls+="ok/";}catch(java.lang.RuntimeException __err){__uls+=__err.getClass().getName()+"/";}if(!__uls.substring(__uls.lastIndexOf("|")+1).equals("ok/"))throw new java.lang.AssertionError("operation outcome differs in case 3");
__uls+=java.lang.String.valueOf(queue.contains("A"))+"|";
}
java.lang.System.out.println("AMP>"+__uls+"<END");
if (!__uls.equals("ok/false|ok/false|java.lang.NullPointerException/true|ok/false|")) throw new java.lang.AssertionError();
}}
