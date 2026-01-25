/**
 * App Store测试
 */
import { describe, it, expect, beforeEach } from 'vitest'
import { create } from 'zustand'
import { renderHook, act } from '@testing-library/react'
import { useAppStore } from './appStore'

describe('App Store', () => {
  beforeEach(() => {
    // 重置store到初始状态
    useAppStore.setState({
      currentRole: 'tourist',
      sidebarCollapsed: false,
      isLoading: false,
      message: null,
    })
  })

  it('应该有正确的初始状态', () => {
    const { result } = renderHook(() => useAppStore())

    expect(result.current.currentRole).toBe('tourist')
    expect(result.current.sidebarCollapsed).toBe(false)
    expect(result.current.isLoading).toBe(false)
    expect(result.current.message).toBe(null)
  })

  it('应该支持切换用户角色', () => {
    const { result } = renderHook(() => useAppStore())

    act(() => {
      result.current.setCurrentRole('enterprise')
    })

    expect(result.current.currentRole).toBe('enterprise')

    act(() => {
      result.current.setCurrentRole('government')
    })

    expect(result.current.currentRole).toBe('government')
  })

  it('应该支持切换侧边栏状态', () => {
    const { result } = renderHook(() => useAppStore())

    expect(result.current.sidebarCollapsed).toBe(false)

    act(() => {
      result.current.toggleSidebar()
    })

    expect(result.current.sidebarCollapsed).toBe(true)

    act(() => {
      result.current.toggleSidebar()
    })

    expect(result.current.sidebarCollapsed).toBe(false)
  })

  it('应该支持设置加载状态', () => {
    const { result } = renderHook(() => useAppStore())

    act(() => {
      result.current.setLoading(true)
    })

    expect(result.current.isLoading).toBe(true)
  })

  it('应该支持设置消息', () => {
    const { result } = renderHook(() => useAppStore())

    act(() => {
      result.current.setMessage('测试消息')
    })

    expect(result.current.message).toBe('测试消息')
  })
})
