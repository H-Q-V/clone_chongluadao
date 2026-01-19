import { serve } from '@hono/node-server'
import app from './src/controller/feature/info.post.js'

const port = process.env.PORT || 3000

serve({
  fetch: app.fetch,
  port: port
})

console.log(`🚀 Server running on http://localhost:${port}`)