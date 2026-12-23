import { requireOptionalNativeModule } from 'expo';

/** Android'de telefonun hesap seçicisi. Modül yoksa (öbür platformlar) null: giriş sayfası düğmeyi göstermez. */
export default requireOptionalNativeModule<{ signIn(clientId: string, nonce: string): Promise<string | null>; identity(): string }>('GoogleGiris');
