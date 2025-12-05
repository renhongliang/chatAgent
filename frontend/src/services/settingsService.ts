/** Settings management service */

import { UserSettings, DEFAULT_SETTINGS } from '../models/UserSettings';
import * as settingsStorage from './settingsStorage';

// Re-export DEFAULT_SETTINGS for use in other components
export { DEFAULT_SETTINGS };

/**
 * Get current user settings
 */
export function getSettings(): UserSettings {
  return settingsStorage.getSettings();
}

/**
 * Update user settings
 */
export function updateSettings(settings: Partial<UserSettings>): void {
  const current = getSettings();
  const updated = { ...current, ...settings };
  settingsStorage.saveSettings(updated);
}

/**
 * Set selected model
 */
export function setSelectedModel(modelId: string): void {
  settingsStorage.updateSetting('selectedModel', modelId);
}

/**
 * Get selected model
 */
export function getSelectedModel(): string {
  return getSettings().selectedModel;
}

/**
 * Set active knowledge bases
 */
export function setActiveKnowledgeBases(kbIds: string[]): void {
  settingsStorage.updateSetting('activeKnowledgeBases', kbIds);
}

/**
 * Get active knowledge bases
 */
export function getActiveKnowledgeBases(): string[] {
  return getSettings().activeKnowledgeBases;
}

/**
 * Toggle knowledge base activation
 */
export function toggleKnowledgeBase(kbId: string): void {
  const current = getActiveKnowledgeBases();
  const index = current.indexOf(kbId);
  
  if (index >= 0) {
    // Remove from active list
    setActiveKnowledgeBases(current.filter(id => id !== kbId));
  } else {
    // Add to active list
    setActiveKnowledgeBases([...current, kbId]);
  }
}

/**
 * Set streaming enabled
 */
export function setStreamingEnabled(enabled: boolean): void {
  settingsStorage.updateSetting('streamingEnabled', enabled);
}

/**
 * Get streaming enabled
 */
export function getStreamingEnabled(): boolean {
  return getSettings().streamingEnabled;
}

/**
 * Reset settings to default
 */
export function resetSettings(): void {
  settingsStorage.saveSettings(DEFAULT_SETTINGS);
}

/**
 * Get product name
 */
export function getProductName(): string {
  return getSettings().productName || DEFAULT_SETTINGS.productName;
}

/**
 * Set product name
 */
export function setProductName(name: string): void {
  settingsStorage.updateSetting('productName', name);
}

/**
 * Get user name
 */
export function getUserName(): string {
  return getSettings().userName || DEFAULT_SETTINGS.userName;
}

/**
 * Set user name
 */
export function setUserName(name: string): void {
  settingsStorage.updateSetting('userName', name);
}

/**
 * Get agent name
 */
export function getAgentName(): string {
  return getSettings().agentName || DEFAULT_SETTINGS.agentName;
}

/**
 * Set agent name
 */
export function setAgentName(name: string): void {
  settingsStorage.updateSetting('agentName', name);
}

