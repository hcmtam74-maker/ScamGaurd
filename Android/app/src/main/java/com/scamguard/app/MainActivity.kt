package com.scamguard.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

private val Navy = Color(0xFF101B33)
private val Green = Color(0xFF16B981)
private val LightBg = Color(0xFFF4F7FB)
private val DarkBg = Color(0xFF0B1220)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { ScamGuardApp() }
    }
}

private enum class Page(val label: String, val icon: ImageVector) {
    Home("Home", Icons.Default.Home),
    Sms("SMS", Icons.Default.Sms),
    Url("URL", Icons.Default.Link),
    History("History", Icons.Default.History),
    Settings("Settings", Icons.Default.Settings)
}

private data class ScanRecord(
    val type: String,
    val input: String,
    val risk: String,
    val time: String = SimpleDateFormat("MMM dd, HH:mm", Locale.US).format(Date())
)

@Composable
private fun ScamGuardApp() {
    var darkMode by remember { mutableStateOf(false) }
    var currentPage by remember { mutableStateOf(Page.Home) }
    var result by remember { mutableStateOf<ScanRecord?>(null) }
    val history = remember { mutableStateListOf<ScanRecord>() }

    val colorScheme = if (darkMode) darkColorScheme(
        primary = Green, secondary = Color(0xFF6EE7B7),
        background = DarkBg, surface = Color(0xFF142036),
        onBackground = Color(0xFFE7EEF8), onSurface = Color(0xFFE7EEF8)
    ) else lightColorScheme(
        primary = Color(0xFF087F5B), secondary = Green,
        background = LightBg, surface = Color.White,
        onBackground = Navy, onSurface = Navy
    )

    MaterialTheme(colorScheme = colorScheme) {
        Scaffold(
            containerColor = MaterialTheme.colorScheme.background,
            bottomBar = {
                NavigationBar(containerColor = MaterialTheme.colorScheme.surface) {
                    Page.entries.forEach { page ->
                        NavigationBarItem(
                            selected = currentPage == page,
                            onClick = { currentPage = page },
                            icon = { Icon(page.icon, contentDescription = page.label) },
                            label = { Text(page.label, fontSize = 10.sp) }
                        )
                    }
                }
            }
        ) { padding ->
            Box(Modifier.fillMaxSize().padding(padding)) {
                when (currentPage) {
                    Page.Home -> Dashboard(
                        onSms = { currentPage = Page.Sms },
                        onUrl = { currentPage = Page.Url },
                        historyCount = history.size
                    )
                    Page.Sms -> SmsChecker(
                        onResult = { record -> result = record; history.add(0, record) },
                        onShowResult = { currentPage = Page.History }
                    )
                    Page.Url -> UrlChecker(
                        onResult = { record -> result = record; history.add(0, record) },
                        onShowResult = { currentPage = Page.History }
                    )
                    Page.History -> HistoryScreen(history, result)
                    Page.Settings -> SettingsScreen(darkMode, { darkMode = it })
                }
            }
        }
    }
}

@Composable
private fun Dashboard(onSms: () -> Unit, onUrl: () -> Unit, historyCount: Int) {
    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(20.dp),
        verticalArrangement = Arrangement.spacedBy(18.dp)
    ) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.size(46.dp).background(Green, RoundedCornerShape(14.dp)), contentAlignment = Alignment.Center) {
                    Icon(Icons.Default.Shield, null, tint = Color.White, modifier = Modifier.size(28.dp))
                }
                Spacer(Modifier.width(12.dp))
                Column {
                    Text("SCAMGUARD", fontWeight = FontWeight.ExtraBold, letterSpacing = 1.5.sp, fontSize = 18.sp)
                    Text("Your digital safety companion", color = MaterialTheme.colorScheme.onSurface.copy(alpha = .6f), fontSize = 12.sp)
                }
                Spacer(Modifier.weight(1f))
                Icon(Icons.Default.VerifiedUser, null, tint = Green, modifier = Modifier.size(26.dp))
            }
        }
        item {
            Card(shape = RoundedCornerShape(24.dp), colors = CardDefaults.cardColors(containerColor = Navy)) {
                Column(Modifier.padding(22.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Surface(color = Green.copy(alpha = .18f), shape = CircleShape) {
                            Row(Modifier.padding(horizontal = 10.dp, vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                                Box(Modifier.size(7.dp).background(Green, CircleShape))
                                Spacer(Modifier.width(6.dp))
                                Text("PROTECTION CENTER", color = Color(0xFF9DECCB), fontSize = 10.sp, fontWeight = FontWeight.Bold)
                            }
                        }
                    }
                    Text("Stay one step ahead\nof online scams.", color = Color.White, fontSize = 25.sp, fontWeight = FontWeight.Bold, lineHeight = 31.sp)
                    Text("Check suspicious messages and links before you trust them.", color = Color(0xFFCBD5E1), fontSize = 13.sp)
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Icon(Icons.Default.Security, null, tint = Green)
                        Spacer(Modifier.width(8.dp))
                        Text("Manual scanning is ready", color = Color.White, fontSize = 12.sp)
                    }
                }
            }
        }
        item { Text("SECURITY TOOLS", fontWeight = FontWeight.Bold, fontSize = 12.sp, letterSpacing = 1.sp) }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                ToolCard("Scan SMS", "Detect suspicious messages", Icons.Default.Sms, Modifier.weight(1f), onSms)
                ToolCard("Check URL", "Inspect a website link", Icons.Default.Link, Modifier.weight(1f), onUrl)
            }
        }
        item {
            Card(shape = RoundedCornerShape(18.dp)) {
                Row(Modifier.fillMaxWidth().padding(18.dp), verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.size(44.dp).background(Green.copy(alpha = .12f), CircleShape), contentAlignment = Alignment.Center) {
                        Icon(Icons.Default.History, null, tint = Green)
                    }
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text("Scan activity", fontWeight = FontWeight.Bold)
                        Text("$historyCount checks recorded on this device", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .6f))
                    }
                    Text("$historyCount", fontWeight = FontWeight.Bold, color = Green, fontSize = 20.sp)
                }
            }
        }
        item {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Default.Lightbulb, null, tint = Color(0xFFE6A23C))
                Spacer(Modifier.width(8.dp))
                Text("Safety tip: Never share your OTP or banking password.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .75f))
            }
        }
        item {
            Text("DEMO MODE: Results are illustrative until the Backend API is connected.", fontSize = 10.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .5f))
        }
    }
}

@Composable
private fun ToolCard(title: String, subtitle: String, icon: ImageVector, modifier: Modifier, onClick: () -> Unit) {
    Card(modifier.clickable(onClick = onClick), shape = RoundedCornerShape(20.dp)) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Box(Modifier.size(42.dp).background(Green.copy(alpha = .12f), RoundedCornerShape(13.dp)), contentAlignment = Alignment.Center) {
                Icon(icon, null, tint = Green)
            }
            Text(title, fontWeight = FontWeight.Bold)
            Text(subtitle, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .6f), minLines = 2)
            Text("START SCAN  →", color = Green, fontWeight = FontWeight.Bold, fontSize = 10.sp)
        }
    }
}

@Composable
private fun SmsChecker(onResult: (ScanRecord) -> Unit, onShowResult: () -> Unit) {
    var message by remember { mutableStateOf("") }
    var scanned by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        ScreenHeading("SMS Scanner", "Check a message for common scam warning signs.")
        OutlinedTextField(
            value = message, onValueChange = { message = it; scanned = false },
            modifier = Modifier.fillMaxWidth().heightIn(min = 180.dp),
            label = { Text("Paste SMS message") },
            placeholder = { Text("Example: Your bank account is locked. Click this link and verify your OTP...") },
            shape = RoundedCornerShape(16.dp)
        )
        Button(
            onClick = {
                val suspicious = listOf("otp", "verify", "urgent", "account", "prize", "click", "password", "bank").any { message.contains(it, true) }
                onResult(ScanRecord("SMS", message.take(100), if (suspicious) "REVIEW" else "LOW"))
                scanned = true
            },
            enabled = message.isNotBlank(),
            modifier = Modifier.fillMaxWidth().height(52.dp),
            shape = RoundedCornerShape(14.dp)
        ) { Icon(Icons.Default.Search, null); Spacer(Modifier.width(8.dp)); Text("Analyze message") }
        if (scanned) {
            ResultPanel("SMS scan saved", "This is a local demonstration result. Connect the AI Backend for a real assessment.", "REVIEW")
            TextButton(onClick = onShowResult) { Text("View scan history") }
        }
        Text("Privacy note: Only the text you paste here is processed in this demo.", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .55f))
    }
}

@Composable
private fun UrlChecker(onResult: (ScanRecord) -> Unit, onShowResult: () -> Unit) {
    var url by remember { mutableStateOf("") }
    var scanned by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        ScreenHeading("URL Checker", "Inspect a link before opening it.")
        OutlinedTextField(
            value = url, onValueChange = { url = it; scanned = false },
            modifier = Modifier.fillMaxWidth(),
            label = { Text("Website URL") },
            placeholder = { Text("https://example.com") },
            leadingIcon = { Icon(Icons.Default.Link, null) },
            shape = RoundedCornerShape(16.dp),
            singleLine = true
        )
        Button(
            onClick = {
                val suspicious = url.contains("@") || url.count { it == '.' } > 3 || !url.startsWith("https://")
                onResult(ScanRecord("URL", url.take(100), if (suspicious) "REVIEW" else "LOW"))
                scanned = true
            },
            enabled = url.isNotBlank(),
            modifier = Modifier.fillMaxWidth().height(52.dp),
            shape = RoundedCornerShape(14.dp)
        ) { Icon(Icons.Default.Shield, null); Spacer(Modifier.width(8.dp)); Text("Check URL") }
        if (scanned) {
            ResultPanel("URL check saved", "This is a basic local demonstration, not a definitive phishing verdict.", "REVIEW")
            TextButton(onClick = onShowResult) { Text("View scan history") }
        }
        Text("Important: Do not open unknown links just to test them.", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .6f))
    }
}

@Composable
private fun ScreenHeading(title: String, subtitle: String) {
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Text(title, fontSize = 25.sp, fontWeight = FontWeight.Bold)
        Text(subtitle, fontSize = 13.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .6f))
    }
}

@Composable
private fun ResultPanel(title: String, detail: String, risk: String) {
    Card(shape = RoundedCornerShape(18.dp), colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF4E5))) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Default.Warning, null, tint = Color(0xFFB76E00))
                Spacer(Modifier.width(8.dp))
                Text(title, color = Color(0xFF754600), fontWeight = FontWeight.Bold)
                Spacer(Modifier.weight(1f))
                Text(risk, color = Color(0xFFB76E00), fontWeight = FontWeight.ExtraBold, fontSize = 11.sp)
            }
            Text(detail, color = Color(0xFF754600), fontSize = 12.sp)
        }
    }
}

@Composable
private fun HistoryScreen(history: List<ScanRecord>, latest: ScanRecord?) {
    Column(Modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        ScreenHeading("Scan History", "Your recent message and link checks.")
        if (history.isEmpty()) {
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Icon(Icons.Default.History, null, tint = Green, modifier = Modifier.size(44.dp))
                    Spacer(Modifier.height(10.dp))
                    Text("No scans yet", fontWeight = FontWeight.Bold)
                    Text("Your completed checks will appear here.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .6f))
                }
            }
        } else {
            LazyColumn(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                items(history) { record ->
                    Card(shape = RoundedCornerShape(16.dp)) {
                        Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                            Icon(if (record.type == "SMS") Icons.Default.Sms else Icons.Default.Link, null, tint = Green)
                            Spacer(Modifier.width(12.dp))
                            Column(Modifier.weight(1f)) {
                                Text(record.type, fontWeight = FontWeight.Bold)
                                Text(record.input, maxLines = 1, overflow = TextOverflow.Ellipsis, fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .6f))
                                Text(record.time, fontSize = 10.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .5f))
                            }
                            Text(record.risk, color = if (record.risk == "LOW") Green else Color(0xFFD97706), fontWeight = FontWeight.Bold, fontSize = 10.sp)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun SettingsScreen(darkMode: Boolean, onDarkModeChange: (Boolean) -> Unit) {
    Column(Modifier.fillMaxSize().padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        ScreenHeading("Settings", "Personalize your ScamGuard experience.")
        Card(shape = RoundedCornerShape(18.dp)) {
            Row(Modifier.fillMaxWidth().padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Default.DarkMode, null, tint = Green)
                Spacer(Modifier.width(12.dp))
                Column(Modifier.weight(1f)) {
                    Text("Dark mode", fontWeight = FontWeight.Bold)
                    Text("Switch between light and dark appearance.", fontSize = 11.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .6f))
                }
                Switch(checked = darkMode, onCheckedChange = onDarkModeChange)
            }
        }
        Card(shape = RoundedCornerShape(18.dp)) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("About ScamGuard", fontWeight = FontWeight.Bold)
                Text("Version 1.0.0 · Student project", fontSize = 12.sp)
                Text("ScamGuard helps users review suspicious SMS messages and URLs. Analysis is currently in demo mode.", fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurface.copy(alpha = .65f))
            }
        }
    }
}
