export type DeviceType = 'router' | 'switch' | 'server'
export type DeviceStatus = 'online' | 'offline'

export type Device = {
  device_id: string
  name: string
  device_type: DeviceType
  ip_address: string
  status: DeviceStatus
}

export type NewDevice = Omit<Device, 'status'>

type DeviceFilters = {
  search?: string
  status?: DeviceStatus | ''
  device_type?: DeviceType | ''
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  })
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    const detail = body?.detail
    const message = Array.isArray(detail)
      ? detail.map((item: { msg?: string }) => item.msg).join('. ')
      : detail
    throw new Error(message || `Request failed (${response.status})`)
  }
  return response.json() as Promise<T>
}

export function getDevices(filters: DeviceFilters = {}, signal?: AbortSignal) {
  const params = new URLSearchParams({ limit: '500' })
  if (filters.search?.trim()) params.set('search', filters.search.trim())
  if (filters.status) params.set('status', filters.status)
  if (filters.device_type) params.set('device_type', filters.device_type)
  return request<Device[]>(`/devices?${params.toString()}`, { signal })
}

export function addDevice(device: NewDevice) {
  return request<Device>('/devices', { method: 'POST', body: JSON.stringify(device) })
}