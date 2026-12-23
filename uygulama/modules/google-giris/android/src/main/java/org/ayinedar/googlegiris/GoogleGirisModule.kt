package org.ayinedar.googlegiris

import androidx.credentials.CredentialManager
import androidx.credentials.CustomCredential
import androidx.credentials.GetCredentialRequest
import androidx.credentials.exceptions.GetCredentialCancellationException
import androidx.credentials.exceptions.GetCredentialException
import androidx.credentials.exceptions.NoCredentialException
import com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential
import expo.modules.kotlin.exception.CodedException
import expo.modules.kotlin.functions.Coroutine
import expo.modules.kotlin.modules.Module
import expo.modules.kotlin.modules.ModuleDefinition

/** S30.6: telefonun kendi hesap seçicisi (Credential Manager). Kimlik belirtecini döndürür, okuyucu vazgeçerse null.
 *  Belirtecin imzasını, sahibini ve tek kullanımlık değerini (nonce) sunucu denetler. */
class GoogleGirisModule : Module() {
  override fun definition() = ModuleDefinition {
    Name("GoogleGiris")

    AsyncFunction("signIn") Coroutine { clientId: String, nonce: String ->
      val activity = appContext.currentActivity ?: throw CodedException("ERR_ACTIVITY", "no activity", null)
      val option = GetSignInWithGoogleOption.Builder(clientId).setNonce(nonce).build()
      val request = GetCredentialRequest.Builder().addCredentialOption(option).build()
      try {
        val credential = CredentialManager.create(activity).getCredential(activity, request).credential
        if (credential !is CustomCredential || credential.type != GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL) {
          throw CodedException("ERR_TYPE", credential.type, null)
        }
        return@Coroutine GoogleIdTokenCredential.createFrom(credential.data).idToken
      } catch (e: GetCredentialCancellationException) {
        // "[16] Account reauth failed": Google uygulamayı tanımıyor (paket adı ve imza kayıtlı değil), okuyucu vazgeçmedi
        if (e.message?.contains("[16]") == true) throw CodedException("ERR_GOOGLE", e.message, e)
        return@Coroutine null
      } catch (e: NoCredentialException) {
        throw CodedException("ERR_NO_ACCOUNT", e.message, e)
      } catch (e: GetCredentialException) {
        throw CodedException("ERR_GOOGLE", "${e.type}: ${e.message}", e)
      }
    }
  }
}
