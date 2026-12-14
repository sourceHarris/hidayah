import AsyncStorage from '@react-native-async-storage/async-storage';

export const SESSION_KEY = 'hidayah_user';

export class SessionExpiredError extends Error {
  constructor() { super('Your session has expired. Please sign in again.'); }
}

/** The signed-in user's session token, or null (older 2.0 builds stored no token). */
export async function sessionToken(): Promise<string | null> {
  try {
    const stored = await AsyncStorage.getItem(SESSION_KEY);
    const token = stored ? JSON.parse(stored)?.token : null;
    return typeof token === 'string' && token ? token : null;
  } catch { return null; }
}

export async function authHeaders(): Promise<Record<string, string>> {
  const token = await sessionToken();
  return token ? { Authorization: 'Bearer ' + token } : {};
}

export function clearSession(): Promise<void> {
  return AsyncStorage.removeItem(SESSION_KEY);
}

/** Removes the session and every on-device record belonging to this account. */
export async function clearAccountData(): Promise<void> {
  // Every app key starts with "hidayah_" (session, du'as, dhikr, saved replies, surahs,
  // prayer settings, caches) except the practice history in trackingService.ts.
  const keys = await AsyncStorage.getAllKeys();
  const remove = keys.filter(key => key.startsWith('hidayah_') || key === '@spiritual_tracking_data');
  if (remove.length) await AsyncStorage.multiRemove(remove);
}
