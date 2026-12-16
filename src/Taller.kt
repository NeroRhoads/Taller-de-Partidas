// Taller de Partidas: versión modificada para Android de Save Garage, no la oficial.
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage) - GNU GPL v3 con los términos de su NOTICE.
package com.nerorhoads.taller

import android.Manifest
import android.app.Activity
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.graphics.Color
import android.net.Uri
import android.net.wifi.WifiManager
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.PowerManager
import android.provider.MediaStore
import android.util.Base64
import android.view.Gravity
import android.webkit.CookieManager
import android.webkit.JavascriptInterface
import android.webkit.URLUtil
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.TextView
import android.widget.Toast
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform
import java.io.File
import java.io.InputStream
import java.net.HttpURLConnection
import java.net.InetSocketAddress
import java.net.Socket
import java.net.URL
import java.util.zip.ZipInputStream

const val PUERTO = 7283
const val INICIO = "http://127.0.0.1:7283/"
const val CARPETA = "TallerDePartidas"

/** El motor de Python: se extrae de assets/sg.zip la primera vez (y en cada actualización) y corre en un hilo. */
object Motor {
    @Volatile var error: String? = null

    private fun preparar(ctx: Context): File {
        val raiz = File(ctx.filesDir, "sg")
        val sello = File(ctx.filesDir, "sg.sello")
        val version = ctx.packageManager.getPackageInfo(ctx.packageName, 0).lastUpdateTime.toString()
        if (raiz.isDirectory && sello.exists() && sello.readText() == version) return raiz
        raiz.deleteRecursively()
        raiz.mkdirs()
        val base = raiz.canonicalPath + File.separator
        ZipInputStream(ctx.assets.open("sg.zip").buffered()).use { zip ->
            while (true) {
                val e = zip.nextEntry ?: break
                val f = File(raiz, e.name)
                if (!f.canonicalPath.startsWith(base)) continue
                if (e.isDirectory) f.mkdirs()
                else {
                    f.parentFile?.mkdirs()
                    f.outputStream().use { zip.copyTo(it) }
                }
            }
        }
        sello.writeText(version)
        return raiz
    }

    fun iniciar(ctx: Context) {
        val raiz = preparar(ctx)
        val datos = File(ctx.filesDir, "datos")
        if (!Python.isStarted()) Python.start(AndroidPlatform(ctx))
        Python.getInstance().getModule("taller").callAttr("start", raiz.absolutePath, datos.absolutePath)
    }

    fun listo(): Boolean = try {
        Socket().use { it.connect(InetSocketAddress("127.0.0.1", PUERTO), 300) }
        true
    } catch (e: Exception) {
        false
    }

    fun errorPython(): String? = try {
        if (Python.isStarted()) Python.getInstance().getModule("taller").callAttr("error")?.toString() else null
    } catch (e: Throwable) {
        null
    }
}

/** Mantiene vivo el motor, el CPU y el Wi-Fi mientras la app trabaja con la PS5. */
class MotorService : Service() {
    private var cpu: PowerManager.WakeLock? = null
    private var wifi: WifiManager.WifiLock? = null
    private var multicast: WifiManager.MulticastLock? = null

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        val nm = getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(NotificationChannel("motor", "Motor", NotificationManager.IMPORTANCE_LOW))
        val abrir = PendingIntent.getActivity(this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE)
        val aviso = Notification.Builder(this, "motor")
            .setContentTitle("Taller de Partidas")
            .setContentText("Motor activo")
            .setSmallIcon(android.R.drawable.stat_sys_upload)
            .setContentIntent(abrir)
            .setOngoing(true)
            .build()
        startForeground(1, aviso, ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
        cpu = (getSystemService(POWER_SERVICE) as PowerManager)
            .newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "taller:motor").apply { acquire() }
        val wm = applicationContext.getSystemService(WIFI_SERVICE) as WifiManager
        @Suppress("DEPRECATION")
        wifi = wm.createWifiLock(WifiManager.WIFI_MODE_FULL_HIGH_PERF, "taller:wifi").apply { acquire() }
        multicast = wm.createMulticastLock("taller:ps5").apply { setReferenceCounted(false); acquire() }
        Thread {
            try {
                Motor.iniciar(this)
            } catch (e: Throwable) {
                Motor.error = e.stackTraceToString()
            }
        }.start()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int) = START_STICKY

    override fun onDestroy() {
        cpu?.release()
        wifi?.release()
        multicast?.release()
        super.onDestroy()
    }
}

class MainActivity : Activity() {
    private lateinit var web: WebView
    private lateinit var estado: TextView
    private var elegir: ValueCallback<Array<Uri>>? = null
    private val ui = Handler(Looper.getMainLooper())

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (Build.VERSION.SDK_INT >= 33) requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 1)
        startForegroundService(Intent(this, MotorService::class.java))
        estado = TextView(this).apply {
            text = "Iniciando el motor…\n(la primera vez tarda un poco)"
            gravity = Gravity.CENTER
            setTextColor(Color.WHITE)
            setBackgroundColor(Color.rgb(16, 15, 39))
            textSize = 16f
            setPadding(40, 40, 40, 40)
        }
        setContentView(estado)
        esperarMotor()
    }

    private fun esperarMotor() {
        Thread {
            val limite = System.currentTimeMillis() + 180_000
            while (System.currentTimeMillis() < limite) {
                if (Motor.listo()) {
                    ui.post { abrirPagina() }
                    return@Thread
                }
                val falla = Motor.error ?: Motor.errorPython()
                if (falla != null) {
                    ui.post { mostrarError(falla) }
                    return@Thread
                }
                Thread.sleep(400)
            }
            ui.post { mostrarError("El motor no respondió en 3 minutos.") }
        }.start()
    }

    private fun mostrarError(texto: String) {
        estado.gravity = Gravity.START
        estado.textSize = 12f
        estado.setTextIsSelectable(true)
        estado.text = "El motor se detuvo con este error (mándaselo a Claude):\n\n$texto"
    }

    private fun abrirPagina() {
        web = WebView(this)
        web.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            mediaPlaybackRequiresUserGesture = false
            setSupportMultipleWindows(false)
            allowFileAccess = false
        }
        web.setBackgroundColor(Color.rgb(16, 15, 39))
        // El puente que espera ui/android-shell.js para guardar archivos en Descargas
        web.addJavascriptInterface(Puente(), "SaveGarageAndroid")
        web.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val u = request.url
                if (u.host == "127.0.0.1" && u.port == PUERTO) return false
                try {
                    startActivity(Intent(Intent.ACTION_VIEW, u))
                } catch (e: Exception) {
                    avisar("No hay app para abrir $u")
                }
                return true
            }
        }
        web.webChromeClient = object : WebChromeClient() {
            override fun onShowFileChooser(view: WebView, callback: ValueCallback<Array<Uri>>, params: FileChooserParams): Boolean {
                elegir?.onReceiveValue(null)
                elegir = callback
                val intent = params.createIntent().apply {
                    if (params.mode == FileChooserParams.MODE_OPEN_MULTIPLE) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)
                }
                return try {
                    startActivityForResult(intent, 7)
                    true
                } catch (e: Exception) {
                    elegir = null
                    false
                }
            }
        }
        web.setDownloadListener { url, _, disposition, mime, _ ->
            if (url.startsWith("http://127.0.0.1:$PUERTO/")) descargar(url, URLUtil.guessFileName(url, disposition, mime))
        }
        setContentView(web)
        web.loadUrl(INICIO)
    }

    @Deprecated("Activity sin AndroidX")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode != 7) return super.onActivityResult(requestCode, resultCode, data)
        val uris = mutableListOf<Uri>()
        if (resultCode == RESULT_OK && data != null) {
            val clip = data.clipData
            if (clip != null) for (i in 0 until clip.itemCount) uris.add(clip.getItemAt(i).uri)
            else data.data?.let { uris.add(it) }
        }
        elegir?.onReceiveValue(if (uris.isEmpty()) null else uris.toTypedArray())
        elegir = null
    }

    @Deprecated("Activity sin AndroidX")
    override fun onBackPressed() {
        if (::web.isInitialized && web.canGoBack()) web.goBack() else super.onBackPressed()
    }

    private fun avisar(texto: String) = ui.post { Toast.makeText(this, texto, Toast.LENGTH_LONG).show() }

    /** Guarda en Descargas/TallerDePartidas y devuelve el nombre con el que quedó. */
    private fun guardar(nombre: String, mime: String, datos: InputStream): String {
        val limpio = nombre.replace(Regex("[\\\\/:*?\"<>|]"), "_").ifBlank { "archivo" }
        val valores = ContentValues().apply {
            put(MediaStore.Downloads.DISPLAY_NAME, limpio)
            put(MediaStore.Downloads.MIME_TYPE, mime.ifBlank { "application/octet-stream" })
            put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/" + CARPETA)
        }
        val uri = contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, valores)
            ?: throw IllegalStateException("Android no dio dónde guardar")
        contentResolver.openOutputStream(uri)!!.use { salida -> datos.use { it.copyTo(salida) } }
        return limpio
    }

    private fun descargar(url: String, nombre: String) {
        Thread {
            try {
                val con = URL(url).openConnection() as HttpURLConnection
                CookieManager.getInstance().getCookie(url)?.let { con.setRequestProperty("Cookie", it) }
                if (con.responseCode != 200) throw IllegalStateException("HTTP ${con.responseCode}")
                val nombreFinal = guardar(nombre, con.contentType ?: "", con.inputStream)
                avisar("Guardado en Descargas/$CARPETA/$nombreFinal")
            } catch (e: Exception) {
                avisar("No se pudo guardar $nombre: ${e.message}")
            }
        }.start()
    }

    inner class Puente {
        @JavascriptInterface
        fun saveBase64(name: String, mime: String, base64: String) {
            try {
                val bytes = Base64.decode(base64, Base64.DEFAULT)
                val nombreFinal = guardar(name, mime, bytes.inputStream())
                avisar("Guardado en Descargas/$CARPETA/$nombreFinal")
            } catch (e: Exception) {
                avisar("No se pudo guardar $name: ${e.message}")
            }
        }

        @JavascriptInterface
        fun saveFailed(name: String) {
            avisar("No se pudo guardar $name")
        }

        @JavascriptInterface
        fun download(href: String, name: String) {
            descargar(href, name)
        }
    }
}
