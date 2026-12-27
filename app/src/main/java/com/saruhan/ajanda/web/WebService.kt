package com.saruhan.ajanda.web

import android.annotation.SuppressLint
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.wifi.WifiManager
import android.os.Build
import android.os.PowerManager
import android.util.Log
import androidx.core.app.NotificationCompat
import androidx.core.app.ServiceCompat
import androidx.core.content.ContextCompat
import com.saruhan.ajanda.AjandaApp
import com.saruhan.ajanda.MainActivity
import com.saruhan.ajanda.R
import com.saruhan.ajanda.core.t
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.io.IOException

private const val CHANNEL = "web"
private const val STOP = "stop"
private const val IDLE_MINUTES = 60

/** Keeps the web link going while the user is in another app or the screen is off. */
class WebService : Service() {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)
    private val link get() = (application as AjandaApp).web
    private var awake: PowerManager.WakeLock? = null
    private var wifi: WifiManager.WifiLock? = null

    override fun onBind(intent: Intent?) = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == STOP) { stopSelf(); return START_NOT_STICKY }
        val type = if (Build.VERSION.SDK_INT >= 29) ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE else 0
        ServiceCompat.startForeground(this, 1, notification(), type)
        if (awake == null) begin()
        return START_NOT_STICKY
    }

    @SuppressLint("WakelockTimeout") // Released in onDestroy, which an hour without a browser brings about.
    private fun begin() {
        awake = getSystemService(PowerManager::class.java).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "ajanda:web").apply { acquire() }
        @Suppress("DEPRECATION")
        val mode = if (Build.VERSION.SDK_INT >= 29) WifiManager.WIFI_MODE_FULL_LOW_LATENCY else WifiManager.WIFI_MODE_FULL_HIGH_PERF
        wifi = applicationContext.getSystemService(WifiManager::class.java).createWifiLock(mode, "ajanda:web").apply { acquire() }
        try {
            link.start()
        } catch (e: IOException) {
            Log.w("Ajanda", "Web link not started", e)
            stopSelf()
        }
        scope.launch {
            var idle = 0
            while (idle < IDLE_MINUTES) { delay(60_000); idle = if (link.browsers > 0) 0 else idle + 1 }
            stopSelf()
        }
    }

    override fun onDestroy() {
        scope.cancel()
        link.stop()
        awake?.release()
        wifi?.release()
    }

    private fun notification() = NotificationCompat.Builder(this, CHANNEL).run {
        getSystemService(NotificationManager::class.java)
            .createNotificationChannel(NotificationChannel(CHANNEL, t("Web bağlantısı"), NotificationManager.IMPORTANCE_LOW))
        val open = Intent(this@WebService, MainActivity::class.java)
        val stop = Intent(this@WebService, WebService::class.java).setAction(STOP)
        setSmallIcon(R.drawable.ic_notification)
        setContentTitle(t("Web bağlantısı açık"))
        setContentText(t("Aynı ağdaki tarayıcıdan Ajanda'yı kullanabilirsiniz."))
        setContentIntent(PendingIntent.getActivity(this@WebService, 0, open, PendingIntent.FLAG_IMMUTABLE))
        addAction(0, t("Kapat"), PendingIntent.getService(this@WebService, 0, stop, PendingIntent.FLAG_IMMUTABLE))
        setOngoing(true)
        build()
    }

    companion object {
        fun start(context: Context) = ContextCompat.startForegroundService(context, Intent(context, WebService::class.java))
        fun stop(context: Context) { context.stopService(Intent(context, WebService::class.java)) }
    }
}
