package com.fraudshield.app.data

import retrofit2.http.Body
import retrofit2.http.POST

data class EmailReq(val text: String, val sender: String)
data class Scores(val safe: Double, val phishing: Double, val promotion: Double)
data class EmailRes(val verdict: String, val reason: String?, val scores: Scores)

interface Api {
    @POST("predict/email")
    suspend fun checkEmail(@Body req: EmailReq): EmailRes
}