import { useEffect, useRef, useCallback } from 'react'
import { API_BASE } from '@/lib/utils'

interface UseProductPollingOptions {
  enabled?: boolean
  interval?: number // in milliseconds
  onUpdate?: () => void
}

/**
 * Custom hook to poll for product count changes and trigger updates
 * @param options - Configuration options
 * @returns Object with current product count and manual refresh function
 */
export function useProductPolling(options: UseProductPollingOptions = {}) {
  const { enabled = true, interval = 5000, onUpdate } = options
  const lastCountRef = useRef<number | null>(null)
  const intervalRef = useRef<NodeJS.Timeout | null>(null)
  const isPollingRef = useRef(false)

  const checkForUpdates = useCallback(async () => {
    if (isPollingRef.current) return // Prevent concurrent checks
    
    try {
      isPollingRef.current = true
      const response = await fetch(`${API_BASE}/products/stats`)
      
      if (!response.ok) {
        console.warn('[Polling] Failed to fetch product stats')
        return
      }
      
      const stats = await response.json()
      const currentCount = stats.totalProducts || 0
      
      if (lastCountRef.current === null) {
        // First check, just store the count
        lastCountRef.current = currentCount
        console.log('[Polling] Initial product count:', currentCount)
      } else if (lastCountRef.current !== currentCount) {
        // Count changed, trigger update
        console.log('[Polling] Product count changed:', lastCountRef.current, '->', currentCount)
        lastCountRef.current = currentCount
        
        if (onUpdate) {
          onUpdate()
        } else {
          // Default: trigger a page refresh notification or custom event
          window.dispatchEvent(new CustomEvent('products-updated', { 
            detail: { count: currentCount } 
          }))
        }
      }
    } catch (error) {
      console.error('[Polling] Error checking for updates:', error)
    } finally {
      isPollingRef.current = false
    }
  }, [onUpdate])

  useEffect(() => {
    if (!enabled) {
      // Clear any existing interval
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
        intervalRef.current = null
      }
      return
    }

    // Initial check
    checkForUpdates()

    // Set up polling interval
    intervalRef.current = setInterval(() => {
      checkForUpdates()
    }, interval)

    // Cleanup
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
        intervalRef.current = null
      }
    }
  }, [enabled, interval, checkForUpdates])

  // Manual refresh function
  const manualRefresh = useCallback(() => {
    lastCountRef.current = null // Reset to force update on next check
    checkForUpdates()
  }, [checkForUpdates])

  return {
    manualRefresh,
    currentCount: lastCountRef.current
  }
}

