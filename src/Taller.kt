// Taller de Partidas: versión modificada para Android de Save Garage, no la oficial.
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage) - GNU GPL v3 con los términos de su NOTICE.
package com.nerorhoads.taller

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.content.res.ColorStateList
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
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
import android.view.View
import android.view.ViewGroup
import android.view.WindowInsets
import android.view.accessibility.AccessibilityNodeInfo
import android.webkit.CookieManager
import android.webkit.JavascriptInterface
import android.webkit.URLUtil
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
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
const val PRACTICA = "practica"
const val ELEGIR_ARCHIVO = 7
const val ELEGIR_MODELOS = 8
// los mismos colores de ui/taller.css
val FONDO = Color.rgb(16, 15, 39)
val ROSA = Color.rgb(255, 77, 141)
val AMARILLO = Color.rgb(255, 209, 102)
val TURQUESA = Color.rgb(92, 225, 214)
val TINTA = Color.rgb(27, 4, 16)
val CLARO = Color.rgb(207, 202, 230)

/** Los modelos 3D del usuario: un zip con manifest.json que se guarda en el espacio privado de la app. */
object Modelos {
    private const val MAX_BYTES = 4L * 1024 * 1024 * 1024

    fun carpeta(ctx: Context) = File(ctx.filesDir, "modelos")
    fun hay(ctx: Context) = File(carpeta(ctx), "manifest.json").isFile

    /** Extrae el zip aparte y solo reemplaza los modelos anteriores si quedó completo. Uno que solo trae autos se suma a
     *  los que ya hay. Devuelve qué hizo, para mostrarlo. */
    fun importar(ctx: Context, uri: Uri, avance: (Long) -> Unit): String {
        val nueva = File(ctx.filesDir, "modelos.nueva")
        nueva.deleteRecursively()
        nueva.mkdirs()
        val base = nueva.canonicalPath + File.separator
        var archivos = 0
        var total = 0L
        try {
            val entrada = ctx.contentResolver.openInputStream(uri) ?: throw IllegalStateException("no se pudo abrir el archivo")
            ZipInputStream(entrada.buffered()).use { zip ->
                val trozo = ByteArray(1 shl 16)
                while (true) {
                    val e = zip.nextEntry ?: break
                    val f = File(nueva, e.name.replace('\\', '/'))
                    if (e.isDirectory || !f.canonicalPath.startsWith(base)) continue
                    if (f.extension.lowercase() !in setOf("glb", "json", "webp", "png")) continue
                    f.parentFile?.mkdirs()
                    f.outputStream().use { salida ->
                        while (true) {
                            val n = zip.read(trozo)
                            if (n < 0) break
                            total += n
                            if (total > MAX_BYTES) throw IllegalStateException("el zip es demasiado grande")
                            salida.write(trozo, 0, n)
                        }
                    }
                    if (++archivos % 20 == 0) avance(total)
                }
            }
            // el manifest puede venir en la raíz o dentro de una sola carpeta
            val raiz = if (File(nueva, "manifest.json").isFile) nueva
            else nueva.listFiles()?.singleOrNull { it.isDirectory && File(it, "manifest.json").isFile }
                ?: throw IllegalStateException("ese zip no trae manifest.json")
            if (!Python.isStarted()) Python.start(AndroidPlatform(ctx))
            val autos = Python.getInstance().getModule("taller").callAttr("sumar_autos", raiz.absolutePath, carpeta(ctx).absolutePath).toInt()
            if (autos > 0) return "se agregaron $autos autos a tus modelos"
            val vieja = File(ctx.filesDir, "modelos.vieja")
            vieja.deleteRecursively()
            val actual = carpeta(ctx)
            if (actual.exists() && !actual.renameTo(vieja)) throw IllegalStateException("no se pudo reemplazar la carpeta anterior")
            if (!raiz.renameTo(actual)) {
                vieja.renameTo(actual)
                throw IllegalStateException("no se pudo guardar la carpeta nueva")
            }
            vieja.deleteRecursively()
            return "$archivos archivos importados"
        } finally {
            nueva.deleteRecursively()
        }
    }
}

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

    /** En práctica usa otra carpeta de datos: nunca se mezcla con las partidas de verdad. */
    fun iniciar(ctx: Context, practica: Boolean) {
        val raiz = preparar(ctx)
        val datos = File(ctx.filesDir, if (practica) "datos-practica" else "datos")
        val modelos = if (Modelos.hay(ctx)) Modelos.carpeta(ctx).absolutePath else ""
        if (!Python.isStarted()) Python.start(AndroidPlatform(ctx))
        Python.getInstance().getModule("taller").callAttr("start", raiz.absolutePath, datos.absolutePath, modelos, practica)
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
    }

    private var arrancado = false

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (!arrancado) {
            arrancado = true
            val practica = intent?.getBooleanExtra(PRACTICA, false) ?: false
            Thread {
                try {
                    Motor.iniciar(this, practica)
                } catch (e: Throwable) {
                    Motor.error = e.stackTraceToString()
                }
            }.start()
        }
        return START_NOT_STICKY      // no revive solo: el modo se elige en la pantalla de inicio
    }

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

    private lateinit var marco: FrameLayout

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (Build.VERSION.SDK_INT >= 33) requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 1)
        marco = FrameLayout(this).apply { setBackgroundColor(FONDO) }
        // el contenido no queda debajo de la barra de estado, la de navegación ni el teclado
        marco.setOnApplyWindowInsetsListener { v, insets ->
            if (Build.VERSION.SDK_INT >= 30) {
                val b = insets.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout() or WindowInsets.Type.ime())
                v.setPadding(b.left, b.top, b.right, b.bottom)
            } else {
                @Suppress("DEPRECATION")
                v.setPadding(insets.systemWindowInsetLeft, insets.systemWindowInsetTop, insets.systemWindowInsetRight, insets.systemWindowInsetBottom)
            }
            insets
        }
        setContentView(marco)
        // si Android cerró la pantalla pero el motor sigue vivo, se vuelve directo a la página
        Thread {
            val listo = Motor.listo()
            ui.post { if (listo) abrirPagina() else mostrarInicio() }
        }.start()
    }

    private fun poner(v: View) {
        marco.removeAllViews()
        marco.addView(v, FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT))
    }

    private fun dp(n: Int) = (n * resources.displayMetrics.density).toInt()

    private fun letrero(texto: String, tam: Float, color: Int = Color.WHITE) = TextView(this).apply {
        text = texto
        textSize = tam
        setTextColor(color)
        typeface = resources.getFont(R.font.onest)
        setPadding(0, dp(2), 0, dp(2))
    }

    /** Opción del menú con los colores de la página: rellena la principal, con borde las demás. */
    private fun opcion(titulo: String, detalle: String, tono: Int, llena: Boolean, alTocar: () -> Unit) = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL
        setPadding(dp(18), dp(14), dp(18), dp(14))
        minimumHeight = dp(72)
        val fondo = GradientDrawable().apply {
            cornerRadius = dp(18).toFloat()
            setColor(if (llena) tono else Color.rgb(21, 19, 47))
            if (!llena) setStroke(dp(2), tono)
        }
        background = RippleDrawable(ColorStateList.valueOf(Color.argb(70, 255, 255, 255)), fondo, null)
        addView(letrero(titulo, 19f, if (llena) TINTA else tono).apply { typeface = resources.getFont(R.font.onest_fuerte) })
        addView(letrero(detalle, 14f, if (llena) TINTA else CLARO))
        layoutParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply {
            setMargins(dp(20), 0, dp(20), dp(12))
        }
        contentDescription = "$titulo. $detalle"
        isFocusable = true
        setAccessibilityDelegate(object : View.AccessibilityDelegate() {
            override fun onInitializeAccessibilityNodeInfo(host: View, info: AccessibilityNodeInfo) {
                super.onInitializeAccessibilityNodeInfo(host, info)
                info.className = Button::class.java.name
            }
        })
        setOnClickListener { alTocar() }
    }

    private fun mostrarInicio() {
        val col = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(0, 0, 0, dp(20))
        }
        // acostado, la portada no ocupa todo el ancho: taparía las opciones
        val m = resources.displayMetrics
        col.addView(ImageView(this).apply {
            setImageResource(R.drawable.portada)
            adjustViewBounds = true
            contentDescription = "Taller de Partidas. Partidas del modo historia de GTA VI en PS5"
        }, LinearLayout.LayoutParams(minOf(m.widthPixels, m.heightPixels), ViewGroup.LayoutParams.WRAP_CONTENT))
        col.addView(opcion("Trabajar con mi PS5", "Baja tu partida, edítala y súbela. También abre las que ya tienes en el teléfono.", ROSA, true) { arrancar(false) })
        col.addView(opcion("Practicar sin consola", "Usa una copia de tu última partida. No usa la red ni cambia la original.", AMARILLO, false) { arrancar(true) })
        val hay = Modelos.hay(this)
        col.addView(opcion(if (hay) "Cambiar o agregar modelos 3D" else "Importar los modelos 3D",
            if (hay) "Modelos 3D listos. Un zip completo los reemplaza; uno de autos se suma." else "Elige el zip que copiaste al teléfono. Sin él, la app funciona sin vista 3D.",
            TURQUESA, false) { pedirModelos() })
        col.addView(letrero("Versión modificada de Save Garage, no la oficial.\nBased on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)", 12f, CLARO).apply {
            setPadding(dp(24), dp(12), dp(24), dp(12))
            setOnClickListener { abrirAfuera(Uri.parse("https://github.com/NotHGM/save-garage")) }
        }, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT))
        poner(ScrollView(this).apply { isFillViewport = true; addView(col) })
    }

    private fun arrancar(practica: Boolean) {
        startForegroundService(Intent(this, MotorService::class.java).putExtra(PRACTICA, practica))
        mostrarEstado("Iniciando el motor…\n(la primera vez tarda un poco)")
        esperarMotor()
    }

    private fun mostrarEstado(texto: String) {
        estado = TextView(this).apply {
            text = texto
            gravity = Gravity.CENTER
            setTextColor(Color.WHITE)
            textSize = 16f
            setPadding(dp(16), dp(16), dp(16), dp(16))
        }
        poner(ScrollView(this).apply { isFillViewport = true; addView(estado) })
    }

    private fun pedirModelos() {
        val i = Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*")
        try {
            @Suppress("DEPRECATION")
            startActivityForResult(i, ELEGIR_MODELOS)
        } catch (e: Exception) {
            avisar("No hay app para elegir archivos")
        }
    }

    private fun importarModelos(uri: Uri) {
        mostrarEstado("Importando los modelos 3D…")
        Thread {
            val texto = try {
                val n = Modelos.importar(applicationContext, uri) { b -> ui.post { estado.text = "Importando los modelos 3D…\n${b / 1_000_000} MB" } }
                "Listo: $n"
            } catch (e: Throwable) {
                "No se pudieron importar: ${e.message}"
            }
            ui.post {
                avisar(texto)
                mostrarInicio()
            }
        }.start()
    }

    /** Python solo arranca una vez por proceso, así que cambiar de modo es cerrar la app y volver a abrirla. */
    private fun volverAlInicio() {
        AlertDialog.Builder(this)
            .setTitle("¿Volver al inicio?")
            .setMessage("Se cierra el motor. Si hay una descarga o un envío en curso, se interrumpe.")
            .setPositiveButton("Volver al inicio") { _, _ ->
                stopService(Intent(this, MotorService::class.java))
                startActivity(Intent.makeRestartActivityTask(componentName))
                Runtime.getRuntime().exit(0)
            }
            .setNegativeButton("Seguir aquí", null)
            .show()
    }

    private fun abrirAfuera(u: Uri) {
        try {
            startActivity(Intent(Intent.ACTION_VIEW, u))
        } catch (e: Exception) {
            avisar("No hay app para abrir $u")
        }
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
        web.setBackgroundColor(FONDO)
        // El puente que espera ui/android-shell.js para guardar archivos en Descargas
        web.addJavascriptInterface(Puente(), "SaveGarageAndroid")
        web.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val u = request.url
                if (u.host == "127.0.0.1" && u.port == PUERTO) return false
                abrirAfuera(u)
                return true
            }
        }
        web.webChromeClient = object : WebChromeClient() {
            override fun onShowFileChooser(view: WebView, callback: ValueCallback<Array<Uri>>, params: FileChooserParams): Boolean {
                elegir?.onReceiveValue(null)
                elegir = callback
                // cualquier tipo: las partidas (SARC0001, memory.dat) no tienen uno que Android conozca
                val intent = Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*").apply {
                    if (params.mode == FileChooserParams.MODE_OPEN_MULTIPLE) putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true)
                }
                return try {
                    startActivityForResult(intent, ELEGIR_ARCHIVO)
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
        poner(web)
        web.loadUrl(INICIO)
    }

    @Deprecated("Activity sin AndroidX")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode == ELEGIR_MODELOS) {
            val uri = data?.data
            if (resultCode == RESULT_OK && uri != null) importarModelos(uri)
            return
        }
        if (requestCode != ELEGIR_ARCHIVO) return super.onActivityResult(requestCode, resultCode, data)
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
        when {
            !::web.isInitialized -> super.onBackPressed()
            web.canGoBack() -> web.goBack()
            else -> volverAlInicio()
        }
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

        /** Volver al menú principal desde la página; pregunta antes, igual que el botón Atrás. */
        @JavascriptInterface
        fun menu() {
            ui.post { volverAlInicio() }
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
