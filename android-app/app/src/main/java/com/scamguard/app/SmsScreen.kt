

package com.scamguard.app

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

@Composable
fun SmsScreen(
    onBack: () -> Unit,
    onAnalyze: (String) -> Unit
) {
    var smsContent by remember { mutableStateOf("") }
    var result by remember {
        mutableStateOf<SmsAnalysisResult?>(null)
    }

    val purple = Color(0xFF6D50A8)

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(20.dp),
        verticalArrangement = Arrangement.Top
    ) {

        Text(
            text = "KIỂM TRA TIN NHẮN SMS",
            style = MaterialTheme.typography.titleLarge
        )

        Spacer(modifier = Modifier.height(12.dp))

        Text(
            text = "ScamGuard giúp bạn kiểm tra tin nhắn có dấu hiệu lừa đảo."
        )

        Spacer(modifier = Modifier.height(8.dp))

        Text(
            text = "Hướng dẫn: Sao chép nội dung tin nhắn và dán vào ô bên dưới."
        )

        Spacer(modifier = Modifier.height(18.dp))

        OutlinedTextField(
            value = smsContent,
            onValueChange = {
                smsContent = it
                result = null
            },
            modifier = Modifier
                .fillMaxWidth()
                .height(150.dp),
            placeholder = {
                Text("Nội dung tin nhắn SMS")
            },
            maxLines = 7
        )

        Spacer(modifier = Modifier.height(8.dp))

        Text("Số ký tự: ${smsContent.length}")

        Spacer(modifier = Modifier.height(16.dp))

        Button(
            onClick = {
                if (smsContent.isNotBlank()) {
                    val analysis = SmsAnalyzer.analyze(smsContent)
                    result = analysis
                    onAnalyze(smsContent.trim())
                }
            },
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(
                containerColor = purple
            ),
            enabled = smsContent.isNotBlank()
        ) {
            Text("GỬI TIN NHẮN ĐỂ KIỂM TRA")
        }

        Spacer(modifier = Modifier.height(12.dp))

        OutlinedButton(
            onClick = {
                smsContent = ""
                result = null
            },
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("XÓA NỘI DUNG")
        }

        Spacer(modifier = Modifier.height(16.dp))

        if (result != null) {

            val currentResult = result!!

            val riskColor = when (currentResult.riskLevel) {
                "HIGH" -> Color(0xFFD32F2F)
                "MEDIUM" -> Color(0xFFE69500)
                else -> Color(0xFF388E3C)
            }

            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(
                    containerColor = riskColor.copy(alpha = 0.10f)
                )
            ) {
                Column(
                    modifier = Modifier.padding(16.dp)
                ) {

                    Text(
                        text = "KẾT QUẢ PHÂN TÍCH",
                        style = MaterialTheme.typography.titleMedium
                    )

                    Spacer(modifier = Modifier.height(12.dp))

                    Text(
                        text = "Mức độ rủi ro: ${currentResult.riskLevel}",
                        color = riskColor,
                        style = MaterialTheme.typography.titleLarge
                    )

                    Spacer(modifier = Modifier.height(12.dp))

                    Text(
                        text = "Lý do nhận diện:",
                        style = MaterialTheme.typography.titleSmall
                    )

                    Text(currentResult.reason)

                    Spacer(modifier = Modifier.height(12.dp))

                    Text(
                        text = "Khuyến nghị:",
                        style = MaterialTheme.typography.titleSmall
                    )

                    Text(currentResult.recommendation)
                }
            }
        }

        Spacer(modifier = Modifier.height(20.dp))

        Button(
            onClick = onBack,
            modifier = Modifier.fillMaxWidth(),
            colors = ButtonDefaults.buttonColors(
                containerColor = purple
            )
        ) {
            Text("QUAY LẠI")
        }

        Spacer(modifier = Modifier.height(12.dp))

        Text(
            text = "Quyền riêng tư: Tin nhắn chỉ được xử lý khi bạn chủ động cung cấp.",
            style = MaterialTheme.typography.bodySmall
        )
    }
}
