/**
 * Main types entry point - re-exports all types
 */

// Common types
export * from './common'

// API types
export * from './api'

// Business types (selective export to avoid ConsumeRequest/ConsumeResponse conflict with api types)
export type { SmartSliceTaskStatus } from './business/masterpiece'
export type { RateLimitStatus } from './business/masterpiece'
export type { GeneratedImageItem } from './business/masterpiece'
export type { GenerationProgress } from './business/masterpiece'
export type { BackgroundImage } from './business/masterpiece'
export type { SmartSliceTask } from './business/masterpiece'
export type { RecognizeResult } from './business/masterpiece'
export type { RecognizeResponse } from './business/masterpiece'
export type { CreateTaskRequest } from './business/masterpiece'
export type { CreateTaskResponse } from './business/masterpiece'
export type { UpdateTaskRequest } from './business/masterpiece'
export type { UpdateTaskResponse } from './business/masterpiece'
export type { GenerateImagesRequest } from './business/masterpiece'
export type { GenerateImagesResponse } from './business/masterpiece'
// Note: ConsumeRequest and ConsumeResponse intentionally not re-exported from business
// to avoid conflict with the api billing types of the same name
export { TaskStatusText, TaskStatusClass } from './business/masterpiece'

export * from './business/gallery'
