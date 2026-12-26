package com.saruhan.ajanda.web

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.edit
import com.saruhan.ajanda.data.Repository
import com.saruhan.ajanda.ui.Editors
import kotlinx.coroutines.delay
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import java.net.Inet4Address
import java.net.InetAddress
import java.net.NetworkInterface
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.Base64

/** Lets a browser on the same network use the app: whether it is on, where to find it, and who may enter. */
class WebLink(private val context: Context, repo: Repository, editors: Editors) {
    private val prefs = context.getSharedPreferences("web", Context.MODE_PRIVATE)
    private val random = SecureRandom()
    private val api = WebApi(context, repo, editors, this)
    private var server: HttpServer? = null
    private val login = Mutex()
    private var failures = 0

    /** Null while off. */
    var port by mutableStateOf<Int?>(null)
        private set
    var code by mutableStateOf("")
        private set
    /** Open browser windows. */
    var browsers by mutableIntStateOf(0)
        private set

    @Synchronized fun start() {
        if (server != null) return
        newCode()
        server = HttpServer({ client ->
            // Only the home network, never mobile data or a VPN.
            client.localAddress.isLoopbackAddress || client.localAddress in addresses()
        }, api::handle).also { it.start((8080..8089).toList() + 0); port = it.port }
    }

    @Synchronized fun stop() {
        server?.stop()
        server = null
        port = null
    }

    @Synchronized fun count(by: Int) { browsers += by }

    private fun newCode() {
        code = "%06d".format(java.util.Locale.ROOT, random.nextInt(1_000_000))
        failures = 0
    }

    /** A pass for a browser that gave the right [attempt], or null. Guesses are taken one at a time, slowly. */
    suspend fun enter(attempt: String): String? = login.withLock {
        if (!same(attempt, code)) {
            delay(1000)
            if (++failures >= 10) newCode()
            return null
        }
        newCode()
        val pass = Base64.getUrlEncoder().withoutPadding().encodeToString(ByteArray(32).also(random::nextBytes))
        passes = (passes + hash(pass)).takeLast(10)
        pass
    }

    fun knows(pass: String?): Boolean = pass != null && hash(pass).let { mine -> passes.any { same(it, mine) } }
    fun leave(pass: String) { passes = passes - hash(pass) }

    /** Every browser has to give a code again. */
    fun forgetAll() {
        passes = emptyList()
        if (server != null) { stop(); start() }
    }

    val hasBrowsers get() = passes.isNotEmpty()
    // Kept as hashes, so that a copy of the settings opens nothing.
    private var passList by mutableStateOf(prefs.getString("passes", "")!!.split(' ').filter { it.isNotEmpty() })
    private var passes: List<String>
        get() = passList
        set(value) { passList = value; prefs.edit { putString("passes", value.joinToString(" ")) } }

    private fun hash(pass: String) =
        Base64.getEncoder().encodeToString(MessageDigest.getInstance("SHA-256").digest(pass.toByteArray()))

    private fun same(a: String, b: String) = MessageDigest.isEqual(a.toByteArray(), b.toByteArray())

    companion object {
        private val Local = listOf("wlan", "swlan", "ap", "eth", "rndis", "usb")

        /** This device's addresses on Wi-Fi, its own hotspot or a cable, Wi-Fi first. */
        fun addresses(): List<InetAddress> = NetworkInterface.getNetworkInterfaces()?.toList().orEmpty()
            .filter { it.isUp && Local.any(it.name::startsWith) }.sortedBy { i -> Local.indexOfFirst(i.name::startsWith) }
            .flatMap { it.inetAddresses.toList() }.filter { it is Inet4Address && it.isSiteLocalAddress }
    }
}
