export function parseSseLine(line) {
  if (!line.startsWith('data:')) return null
  try {
    return JSON.parse(line.slice(5).trim())
  } catch {
    return null
  }
}

export async function consumeSseResponse(response, onEvent, signal) {
  if (!response.body) throw new Error('Streaming is not supported by this browser.')
  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    if (signal?.aborted) {
      await reader.cancel()
      return
    }
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const parts = buffer.split('\n\n')
    buffer = parts.pop() || ''
    for (const part of parts) {
      const event = parseSseLine(part)
      if (event) onEvent(event)
    }
  }
  if (buffer) {
    const event = parseSseLine(buffer)
    if (event) onEvent(event)
  }
}
