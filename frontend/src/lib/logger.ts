/** Logging configuration for the conversational frontend */
import { config } from '../config';

// Define log levels
export enum LogLevel {
  DEBUG = 'DEBUG',
  INFO = 'INFO',
  WARN = 'WARN',
  ERROR = 'ERROR'
}

// Logger interface
interface Logger {
  debug: (message: string, meta?: any) => void;
  info: (message: string, meta?: any) => void;
  warn: (message: string, meta?: any) => void;
  error: (message: string, meta?: any) => void;
}

// Console logger implementation
class ConsoleLogger implements Logger {
  private level: LogLevel;

  constructor(level: LogLevel = LogLevel.INFO) {
    this.level = level;
  }

  debug(message: string, meta?: any): void {
    if (this.shouldLog(LogLevel.DEBUG)) {
      console.debug(`[${LogLevel.DEBUG}] ${new Date().toISOString()} - ${message}`, meta);
    }
  }

  info(message: string, meta?: any): void {
    if (this.shouldLog(LogLevel.INFO)) {
      console.info(`[${LogLevel.INFO}] ${new Date().toISOString()} - ${message}`, meta);
    }
  }

  warn(message: string, meta?: any): void {
    if (this.shouldLog(LogLevel.WARN)) {
      console.warn(`[${LogLevel.WARN}] ${new Date().toISOString()} - ${message}`, meta);
    }
  }

  error(message: string, meta?: any): void {
    if (this.shouldLog(LogLevel.ERROR)) {
      console.error(`[${LogLevel.ERROR}] ${new Date().toISOString()} - ${message}`, meta);
    }
  }

  private shouldLog(level: LogLevel): boolean {
    const levels = [LogLevel.DEBUG, LogLevel.INFO, LogLevel.WARN, LogLevel.ERROR];
    return levels.indexOf(level) >= levels.indexOf(this.level);
  }
}

// Create a singleton logger instance
const logger: Logger = new ConsoleLogger(
  (process.env.NODE_ENV === 'development') ? LogLevel.DEBUG : LogLevel.INFO
);

// Export the logger instance and types
export { logger, ConsoleLogger };
export type { Logger };