package com.fraudshield.app.data

import kotlinx.coroutines.delay
import java.io.IOException

class Repo(private val api: Api = Net.api) {
    suspend fun scan(text: String, sender: String): EmailRes {
        val req = EmailReq(text.take(10_000), sender.trim())
        return try {
            api.checkEmail(req)
        } catch (e: IOException) {
            delay(2000)
            api.checkEmail(req)
        }
    }
}