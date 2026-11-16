
package com.scamguard.app

import android.Manifest
import android.content.Context
import android.os.Build
import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        setContent {
            ScamGuardTestScreen()
        }
    }

    @Composable
    fun ScamGuardTestScreen() {

        // =====================================
        // 1. LƯU TRẠNG THÁI BẢO VỆ
        // =====================================

        val preferences = remember {
            getSharedPreferences(
                "scamguard_settings",
                Context.MODE_PRIVATE
            )
        }

        var protectionEnabled by remember {
            mutableStateOf(
                preferences.getBoolean(
                    "protection_enabled",
                    true
                )
            )
        }

        // =====================================
        // 2. ĐIỀU HƯỚNG MÀN HÌNH
        // =====================================

        var showSecurityScreen by remember {
            mutableStateOf(false)
        }

        var showSmsScreen by remember {
            mutableStateOf(false)
        }

        // =====================================
        // 3. DỮ LIỆU THÔNG BÁO CHỜ CẤP QUYỀN
        // =====================================

        var pendingRisk by remember {
            mutableStateOf("HIGH")
        }

        var pendingReason by remember {
            mutableStateOf("")
        }

        var pendingRecommendation by remember {
            mutableStateOf("")
        }

        // =====================================
        // 4. XIN QUYỀN THÔNG BÁO
        // =====================================

        val permissionLauncher =
            rememberLauncherForActivityResult(
                contract = ActivityResultContracts.RequestPermission()
            ) { isGranted ->

                if (isGranted && protectionEnabled) {

                    NotificationHelper.showRiskNotification(
                        context = this@MainActivity,
                        riskLevel = pendingRisk,
                        reason = pendingReason,
                        recommendation = pendingRecommendation
                    )

                    Toast.makeText(
                        this@MainActivity,
                        "Đã gửi thông báo ScamGuard",
                        Toast.LENGTH_SHORT
                    ).show()

                } else {

                    Toast.makeText(
                        this@MainActivity,
                        "Bạn chưa cấp quyền thông báo hoặc đã tắt bảo vệ",
                        Toast.LENGTH_LONG
                    ).show()
                }
            }

        // =====================================
        // 5. HÀM GỬI THÔNG BÁO
        // =====================================

        fun sendTestNotification(
            riskLevel: String,
            reason: String,
            recommendation: String
        ) {

            // Không gửi thông báo khi tắt bảo vệ
            if (!protectionEnabled) {

                Toast.makeText(
                    this@MainActivity,
                    "Bạn đang tắt chế độ bảo vệ",
                    Toast.LENGTH_SHORT
                ).show()

                return
            }

            // Kiểm tra quyền thông báo
            val hasPermission =
                NotificationHelper.hasNotificationPermission(
                    this@MainActivity
                )

            if (!hasPermission) {

                pendingRisk = riskLevel
                pendingReason = reason
                pendingRecommendation = recommendation

                if (Build.VERSION.SDK_INT >= 33) {

                    permissionLauncher.launch(
                        Manifest.permission.POST_NOTIFICATIONS
                    )

                } else {

                    Toast.makeText(
                        this@MainActivity,
                        "Vui lòng bật thông báo trong cài đặt ứng dụng",
                        Toast.LENGTH_LONG
                    ).show()
                }

                return
            }

            // Đã có quyền thì gửi thông báo
            NotificationHelper.showRiskNotification(
                context = this@MainActivity,
                riskLevel = riskLevel,
                reason = reason,
                recommendation = recommendation
            )
        }

        // =====================================
        // 6. MÀN HÌNH KIỂM TRA SMS
        // =====================================

        if (showSmsScreen) {

            SmsScreen(

                onBack = {
                    showSmsScreen = false
                },

                onAnalyze = { smsText ->

                    // Phân tích SMS bằng bộ quy tắc hiện tại
                    val analysis = SmsAnalyzer.analyze(smsText)

                    val riskLevel = analysis.riskLevel
                    val reason = analysis.reason
                    val recommendation = analysis.recommendation

                    // Hiển thị kết quả
                    Toast.makeText(
                        this@MainActivity,
                        "Kết quả phân tích SMS: $riskLevel",
                        Toast.LENGTH_LONG
                    ).show()

                    // =====================================
                    // 7. LƯU LỊCH SỬ PHÂN TÍCH
                    // KHÔNG LƯU NỘI DUNG SMS
                    // =====================================

                    val historyPreferences =
                        getSharedPreferences(
                            "scamguard_history",
                            Context.MODE_PRIVATE
                        )

                    val historyKey =
                        "scan_${System.currentTimeMillis()}"

                    val historyValue =
                        "Mức độ: $riskLevel | Lý do: $reason"

                    historyPreferences.edit()
                        .putString(historyKey, historyValue)
                        .apply()

                    // =====================================
                    // 8. GỬI THÔNG BÁO THEO MỨC ĐỘ
                    // =====================================

                    when (riskLevel.uppercase()) {

                        "HIGH" -> {

                            sendTestNotification(
                                riskLevel = "HIGH",
                                reason = reason,
                                recommendation = recommendation
                            )
                        }

                        "MEDIUM" -> {

                            sendTestNotification(
                                riskLevel = "MEDIUM",
                                reason = reason,
                                recommendation = recommendation
                            )
                        }

                        "LOW" -> {

                            sendTestNotification(
                                riskLevel = "LOW",
                                reason = reason,
                                recommendation = recommendation
                            )
                        }

                        else -> {

                            Toast.makeText(
                                this@MainActivity,
                                "Không xác định được mức độ rủi ro",
                                Toast.LENGTH_SHORT
                            ).show()
                        }
                    }

                    // TODO:
                    // Kết nối API Backend Python sau khi TV2 hoàn thành.
                }
            )

        } else if (showSecurityScreen) {

            // =====================================
            // 9. MÀN HÌNH BẢO MẬT
            // =====================================

            SecurityScreen(
                onBack = {
                    showSecurityScreen = false
                }
            )

        } else {

            // =====================================
            // 10. MÀN HÌNH CHÍNH SCAMGUARD
            // =====================================

            Surface(
                modifier = Modifier.fillMaxSize(),
                color = MaterialTheme.colorScheme.background
            ) {

                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(24.dp),

                    horizontalAlignment = Alignment.CenterHorizontally,

                    verticalArrangement = Arrangement.Center
                ) {

                    Text(
                        text = "SCAMGUARD",
                        style = MaterialTheme.typography.headlineLarge
                    )

                    Text(
                        text = "Hệ thống cảnh báo lừa đảo",
                        modifier = Modifier.padding(top = 12.dp)
                    )

                    Spacer(
                        modifier = Modifier.height(24.dp)
                    )

                    // =====================================
                    // 11. CHẾ ĐỘ BẢO VỆ
                    // =====================================

                    Text(
                        text = "Chế độ bảo vệ"
                    )

                    Switch(
                        checked = protectionEnabled,

                        onCheckedChange = { isEnabled ->

                            protectionEnabled = isEnabled

                            // Lưu trạng thái vào bộ nhớ ứng dụng
                            preferences.edit()
                                .putBoolean(
                                    "protection_enabled",
                                    isEnabled
                                )
                                .apply()

                            val message =
                                if (isEnabled) {
                                    "Bạn đã bật chế độ bảo vệ"
                                } else {
                                    "Bạn đã tắt chế độ bảo vệ"
                                }

                            Toast.makeText(
                                this@MainActivity,
                                message,
                                Toast.LENGTH_SHORT
                            ).show()
                        }
                    )

                    Text(
                        text = if (protectionEnabled) {
                            "Đang bật bảo vệ"
                        } else {
                            "Đang tắt bảo vệ"
                        }
                    )

                    Spacer(
                        modifier = Modifier.height(20.dp)
                    )

                    // =====================================
                    // 12. THỬ CẢNH BÁO HIGH
                    // =====================================

                    Button(
                        onClick = {

                            sendTestNotification(
                                riskLevel = "HIGH",
                                reason = "Phát hiện dấu hiệu lừa đảo hoặc chiếm đoạt tài sản.",
                                recommendation = "Không nhấn vào liên kết, không cung cấp mật khẩu hoặc mã OTP."
                            )
                        },

                        modifier = Modifier.fillMaxWidth()
                    ) {

                        Text("THỬ CẢNH BÁO HIGH")
                    }

                    Spacer(
                        modifier = Modifier.height(8.dp)
                    )

                    // =====================================
                    // 13. THỬ CẢNH BÁO MEDIUM
                    // =====================================

                    Button(
                        onClick = {

                            sendTestNotification(
                                riskLevel = "MEDIUM",
                                reason = "Nội dung có dấu hiệu đáng ngờ, cần kiểm tra kỹ.",
                                recommendation = "Hãy xác minh người gửi trước khi thực hiện giao dịch."
                            )
                        },

                        modifier = Modifier.fillMaxWidth()
                    ) {

                        Text("THỬ CẢNH BÁO MEDIUM")
                    }

                    Spacer(
                        modifier = Modifier.height(8.dp)
                    )

                    // =====================================
                    // 14. THỬ KẾT QUẢ LOW
                    // =====================================

                    Button(
                        onClick = {

                            sendTestNotification(
                                riskLevel = "LOW",
                                reason = "Chưa phát hiện dấu hiệu lừa đảo rõ ràng.",
                                recommendation = "Bạn vẫn nên kiểm tra người gửi và nội dung trước khi thực hiện yêu cầu."
                            )
                        },

                        modifier = Modifier.fillMaxWidth()
                    ) {

                        Text("THỬ KẾT QUẢ LOW")
                    }

                    Spacer(
                        modifier = Modifier.height(20.dp)
                    )

                    // =====================================
                    // 15. MỞ MÀN HÌNH SMS
                    // =====================================

                    Button(
                        onClick = {
                            showSmsScreen = true
                        },

                        modifier = Modifier.fillMaxWidth()
                    ) {

                        Text("KIỂM TRA TIN NHẮN SMS")
                    }

                    Spacer(
                        modifier = Modifier.height(8.dp)
                    )

                    // =====================================
                    // 16. MỞ MÀN HÌNH BẢO MẬT
                    // =====================================

                    Button(
                        onClick = {
                            showSecurityScreen = true
                        },

                        modifier = Modifier.fillMaxWidth()
                    ) {

                        Text("BẢO MẬT & QUYỀN RIÊNG TƯ")
                    }
                }
            }
        }
    }
}
