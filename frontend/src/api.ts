import type { Product, ProductInput } from './inventory'
async function request<T>(path = '', init?: RequestInit): Promise<T> {
  const response = await fetch('/api/products' + path, {
    ...init, headers: { Accept: 'application/json', ...(init?.body ? { 'Content-Type': 'application/json' } : {}), ...init?.headers }
  })
  if (!response.ok) {
    const problem = await response.json().catch(() => null)
    const errors = problem?.errors && typeof problem.errors === 'object'
      ? Object.values(problem.errors).flat().filter((x): x is string => typeof x === 'string').join(' ') : ''
    const title = typeof problem?.title === 'string' ? problem.title : 'HTTP ' + response.status
    throw new Error(errors || title)
  }
  if (response.status === 204) return undefined as T
  return await response.json() as T
}
export const api = {
  list: (signal?: AbortSignal) => request<Product[]>('', { signal }),
  create: (input: ProductInput) => request<Product>('', { method: 'POST', body: JSON.stringify(input) }),
  update: (id: number, input: ProductInput) => request<void>('/' + id, { method: 'PUT', body: JSON.stringify(input) }),
  remove: (id: number) => request<void>('/' + id, { method: 'DELETE' })
}
