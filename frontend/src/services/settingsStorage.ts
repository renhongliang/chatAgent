/** LocalStorage settings storage service */

import { UserSettings, DEFAULT_SETTINGS } from '../models/UserSettings';

const SETTINGS_KEY = 'user_settings';

/**
 * Get user settings from localStorage
 */
export function getSettings(): UserSettings {
  try {
    const data = localStorage.getItem(SETTINGS_KEY);
    if (!data) {
      return DEFAULT_SETTINGS;
    }
    return JSON.parse(data) as UserSettings;
  } catch (error) {
    console.error('Error loading settings from localStorage:', error);
    return DEFAULT_SETTINGS;
  }
}

/**
 * Save user settings to localStorage
 */
export function saveSettings(settings: UserSettings): void {
  try {
    settings.updatedAt = new Date().toISOString();
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
  } catch (error) {
    console.error('Error saving settings to localStorage:', error);
  }
}

/**
 * Update a specific setting field
 */
export function updateSetting<K extends keyof UserSettings>(
  key: K,
  value: UserSettings[K]
): void {
  const settings = getSettings();
  settings[key] = value;
  saveSettings(settings);
}

