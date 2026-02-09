/** Emoji helper utilities for the conversational frontend */
import { EmojiSupport } from '../types/chat';

// Define emoji mapping for different contexts
const EMOJI_CONTEXT_MAP: Record<string, string[]> = {
  positive: ['👍', '✅', '🎉', '👏', '🚀', '✨'],
  negative: ['👎', '❌', '⚠️', '🛑', '🚨', '💔'],
  neutral: ['ℹ️', '❓', '💡', '🎯', '📍', '🔄'],
  action: ['➡️', '⬇️', '⬆️', '⬅️', '🔍', '📊']
};

// Emoji helper class
class EmojiHelper {
  /**
   * Get appropriate emojis for a given context
   * @param context The context for emoji selection (positive, negative, neutral, action)
   * @returns Array of emojis relevant to the context
   */
  static getContextualEmojis(context: keyof typeof EMOJI_CONTEXT_MAP): string[] {
    return EMOJI_CONTEXT_MAP[context] || [];
  }

  /**
   * Check if a string contains emojis
   * @param text The text to check for emojis
   * @returns Boolean indicating if text contains emojis
   */
  static hasEmojis(text: string): boolean {
    const emojiRegex = /[\u{1F600}-\u{1F64F}]|[\u{1F300}-\u{1F5FF}]|[\u{1F680}-\u{1F6FF}]|[\u{1F1E0}-\u{1F1FF}]|[\u{2600}-\u{26FF}]|[\u{2700}-\u{27BF}]/gu;
    return emojiRegex.test(text);
  }

  /**
   * Extract emojis from a string
   * @param text The text to extract emojis from
   * @returns Array of emojis found in the text
   */
  static extractEmojis(text: string): string[] {
    const emojiRegex = /[\u{1F600}-\u{1F64F}]|[\u{1F300}-\u{1F5FF}]|[\u{1F680}-\u{1F6FF}]|[\u{1F1E0}-\u{1F1FF}]|[\u{2600}-\u{26FF}]|[\u{2700}-\u{27BF}]/gu;
    return text.match(emojiRegex) || [];
  }

  /**
   * Replace emoji keywords in text with actual emojis
   * @param text The text containing emoji keywords like ':thumbs_up:'
   * @returns Text with emoji keywords replaced by actual emojis
   */
  static replaceKeywords(text: string): string {
    const emojiKeywords: Record<string, string> = {
      ':thumbs_up:': '👍',
      ':thumbs_down:': '👎',
      ':check:': '✅',
      ':cross:': '❌',
      ':info:': 'ℹ️',
      ':warning:': '⚠️',
      ':celebrate:': '🎉',
      ':rocket:': '🚀',
      ':sparkles:': '✨',
      ':heart:': '❤️',
      ':fire:': '🔥',
      ':star:': '⭐'
    };

    let result = text;
    for (const [keyword, emoji] of Object.entries(emojiKeywords)) {
      result = result.replace(new RegExp(keyword, 'g'), emoji);
    }

    return result;
  }

  /**
   * Validate emoji support configuration
   * @param config The emoji support configuration to validate
   * @returns Boolean indicating if configuration is valid
   */
  static validateConfig(config: EmojiSupport): boolean {
    if (typeof config.enabled !== 'boolean') {
      return false;
    }

    if (config.supportedEmojis && !Array.isArray(config.supportedEmojis)) {
      return false;
    }

    if (config.categoryFilter && !Array.isArray(config.categoryFilter)) {
      return false;
    }

    return true;
  }

  /**
   * Apply emoji support configuration to text
   * @param text The text to enhance with emojis
   * @param config The emoji support configuration
   * @returns Enhanced text with emojis if enabled
   */
  static applyConfiguration(text: string, config: EmojiSupport): string {
    if (!config.enabled) {
      return text;
    }

    // Apply keyword replacement if enabled
    return EmojiHelper.replaceKeywords(text);
  }
}

// Export the emoji helper class and types
export { EmojiHelper };
export type { EmojiSupport };