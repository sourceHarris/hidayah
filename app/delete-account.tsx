import React, { useState } from 'react';
import { ActivityIndicator, Alert, Linking, Platform, TextInput, TouchableOpacity, View } from 'react-native';
import { useRouter } from 'expo-router';
import { AppText as Text } from '../components/Typography';
import { Card, Page, ui } from '../components/DesignSystem';
import { useTheme, fonts } from '../contexts/ThemeContext';
import { API_BASE } from '../constants/config';
import { fetchWithTimeout } from '../utils/fetchWithTimeout';
import { authHeaders, clearAccountData } from '../utils/session';

export default function DeleteAccountScreen() {
  const { colors } = useTheme(); const router = useRouter();
  const [password, setPassword] = useState(''), [loading, setLoading] = useState(false), [error, setError] = useState('');

  const remove = async () => {
    setLoading(true); setError('');
    try {
      const response = await fetchWithTimeout(API_BASE + '/account/delete', {
        method: 'POST', headers: { 'Content-Type': 'application/json', ...(await authHeaders()) }, body: JSON.stringify({ password }),
      });
      const data = await response.json().catch(() => null);
      if (!response.ok) throw new Error(typeof data?.detail === 'string' ? data.detail : 'Your account could not be deleted. Please try again.');
      await clearAccountData();
      router.replace('/login');
    } catch (cause) {
      const message = cause instanceof Error ? cause.message : '';
      setError(/network|fetch/i.test(message) ? 'Hidayah could not reach the server. Check your internet connection, then try again.' : message || 'Your account could not be deleted. Please try again.');
    } finally { setLoading(false); }
  };
  const confirm = () => {
    if (!password || loading) { setError('Enter your password to confirm.'); return; }
    const title = 'Delete your account permanently?', body = 'Your account, chat history and reflections are removed from our server, and your Hidayah data is cleared from this device. This cannot be undone.';
    if (Platform.OS === 'web') { if (window.confirm(title + '\n\n' + body)) void remove(); }
    else Alert.alert(title, body, [{ text: 'Cancel', style: 'cancel' }, { text: 'Delete account', style: 'destructive', onPress: () => void remove() }]);
  };

  return <Page title="Delete account" subtitle="" back>
    <Card>
      <Text style={[ui.body, { color: colors.textPrimary }]}>Deleting your account permanently removes from our server:</Text>
      <Text style={[ui.body, { color: colors.textSecondary }]}>• Your name, email and password{'\n'}• Your AI guide questions and mood reflections{'\n'}• Any synced checklists</Text>
      <Text style={[ui.body, { color: colors.textSecondary }]}>Your practice history, du&apos;as, dhikr counts and saved replies on this device are also cleared. This cannot be undone.</Text>
    </Card>
    <View style={{ gap: 8 }}>
      <Text style={[ui.caption, { color: colors.textPrimary, fontWeight: '600' }]}>Password</Text>
      <TextInput value={password} onChangeText={value => { setPassword(value); setError(''); }} secureTextEntry autoComplete="current-password" textContentType="password" editable={!loading} placeholder="Enter your password to confirm" placeholderTextColor={colors.textSecondary} accessibilityLabel="Password" onSubmitEditing={confirm}
        style={{ minHeight: 50, borderWidth: 1, borderRadius: 11, paddingHorizontal: 14, fontFamily: fonts.body, fontSize: 15, color: colors.textPrimary, borderColor: colors.border, backgroundColor: colors.cardBackground }} />
    </View>
    {!!error && <Text accessibilityRole="alert" style={[ui.body, { color: colors.danger }]}>{error}</Text>}
    <TouchableOpacity accessibilityRole="button" accessibilityLabel="Delete account permanently" accessibilityState={{ disabled: loading, busy: loading }} disabled={loading} onPress={confirm} style={[ui.primaryButton, { backgroundColor: colors.danger, opacity: loading ? .7 : 1 }]}>
      {loading ? <ActivityIndicator color={colors.onPrimary} /> : <Text style={{ color: colors.onPrimary, fontFamily: fonts.body, fontSize: 15, fontWeight: '600' }}>Delete account permanently</Text>}
    </TouchableOpacity>
    <TouchableOpacity accessibilityRole="link" onPress={() => void Linking.openURL(API_BASE + '/privacy')} style={{ minHeight: 44, justifyContent: 'center', alignItems: 'center' }}>
      <Text style={[ui.caption, { color: colors.primary }]}>Read the privacy policy</Text>
    </TouchableOpacity>
  </Page>;
}
