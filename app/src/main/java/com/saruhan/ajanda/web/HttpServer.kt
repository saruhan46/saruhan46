package com.saruhan.ajanda.web

import android.util.Log
import kotlinx.coroutines.runBlocking
import java.io.BufferedInputStream
import java.io.IOException
import java.io.InputStream
import java.io.OutputStream
import java.net.InetSocketAddress
import java.net.ServerSocket
import java.net.Socket
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.RejectedExecutionException
import java.util.concurrent.SynchronousQueue
import java.util.concurrent.ThreadPoolExecutor
import java.util.concurrent.TimeUnit

/** Refuses a request with [status]. */
class HttpError(val status: Int) : Exception("HTTP $status")

class Request(val method: String, val path: String, private val headers: Map<String, String>, private val input: InputStream) {
    fun header(name: String): String? = headers[name.lowercase()]

    fun cookie(name: String): String? =
        header("cookie")?.split(';')?.map { it.trim() }?.find { it.startsWith("$name=") }?.substringAfter('=')

    /** The body, read only when asked for so that strangers cannot fill the memory. */
    fun body(limit: Int): ByteArray {
        val length = header("content-length")?.toIntOrNull() ?: throw HttpError(411)
        if (length !in 0..limit) throw HttpError(413)
        val bytes = ByteArray(length)
        var at = 0
        while (at < length) {
            val read = input.read(bytes, at, length - at)
            if (read < 0) throw HttpError(400)
            at += read
        }
        return bytes
    }
}

class Reply(
    val status: Int, val type: String = "text/plain", val body: ByteArray = ByteArray(0), val headers: Map<String, String> = emptyMap(),
    /** Writes an endless body in place of [body], until it throws because the browser has gone. */
    val stream: (suspend (OutputStream) -> Unit)? = null,
)

/** Just enough HTTP/1.1 for a browser on the same network: one request per connection. */
class HttpServer(private val accepts: (Socket) -> Boolean, private val handle: suspend (Request) -> Reply) {
    private val socket = ServerSocket()
    private val open: MutableSet<Socket> = ConcurrentHashMap.newKeySet()
    private val workers = ThreadPoolExecutor(0, 48, 20, TimeUnit.SECONDS, SynchronousQueue())
    val port get() = socket.localPort

    /** Listens on the first free one of [ports]. */
    fun start(ports: List<Int>) {
        socket.reuseAddress = true
        ports.firstOrNull { port ->
            try { socket.bind(InetSocketAddress(port)); true } catch (_: IOException) { false }
        } ?: throw IOException("No free port")
        Thread({
            while (!socket.isClosed) {
                val client = try { socket.accept() } catch (_: IOException) { continue }
                open += client
                try { workers.execute { serve(client) } } catch (_: RejectedExecutionException) { drop(client) }
            }
        }, "web").start()
    }

    fun stop() {
        socket.close()
        open.forEach(::drop)
        workers.shutdown()
    }

    private fun drop(client: Socket) {
        open -= client
        try { client.close() } catch (_: IOException) {}
    }

    private fun serve(client: Socket) {
        try {
            if (!accepts(client)) return
            client.soTimeout = 15_000
            client.tcpNoDelay = true
            val reply = try {
                val request = read(BufferedInputStream(client.getInputStream()))
                runBlocking { handle(request) }
            } catch (e: HttpError) {
                Reply(e.status)
            } catch (e: IOException) {
                throw e
            } catch (e: Exception) {
                Log.w("Ajanda", "Web request failed", e)
                Reply(500)
            }
            write(reply, client.getOutputStream())
        } catch (_: IOException) {
            // The browser went away.
        } finally {
            drop(client)
        }
    }

    private fun read(input: InputStream): Request {
        var budget = 16_384
        fun line(): String {
            val out = StringBuilder()
            while (true) {
                val c = input.read()
                if (c < 0 || --budget < 0) throw HttpError(400)
                if (c == '\n'.code) return out.toString().removeSuffix("\r")
                out.append(c.toChar())
            }
        }
        val first = line().split(' ')
        if (first.size != 3) throw HttpError(400)
        val headers = HashMap<String, String>()
        while (true) {
            val line = line()
            if (line.isEmpty()) break
            headers[line.substringBefore(':').trim().lowercase()] = line.substringAfter(':').trim()
        }
        return Request(first[0], first[1].substringBefore('?'), headers, input)
    }

    private fun write(reply: Reply, out: OutputStream) {
        val head = buildString {
            append("HTTP/1.1 ${reply.status} ${if (reply.status < 400) "OK" else "Error"}\r\n")
            append("Content-Type: ${reply.type}\r\nConnection: close\r\n")
            if (reply.stream == null) append("Content-Length: ${reply.body.size}\r\n")
            append("X-Content-Type-Options: nosniff\r\nX-Frame-Options: DENY\r\nReferrer-Policy: no-referrer\r\n")
            append("Content-Security-Policy: default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:\r\n")
            (mapOf("Cache-Control" to "no-store") + reply.headers).forEach { (name, value) -> append("$name: $value\r\n") }
            append("\r\n")
        }
        out.write(head.toByteArray(Charsets.ISO_8859_1))
        out.write(reply.body)
        out.flush()
        reply.stream?.let { runBlocking { it(out) } }
    }
}
