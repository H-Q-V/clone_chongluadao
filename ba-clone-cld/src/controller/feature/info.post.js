import { Hono } from 'hono'
import { cors } from 'hono/cors'  // Thêm import này
import { GoogleGenerativeAI } from '@google/generative-ai'

const app = new Hono()

// Thêm middleware CORS ngay sau tạo app
app.use('/*', cors({
  origin: ['http://localhost:5173'],  // Cho phép Vue dev server
  allowMethods: ['POST', 'GET'],      // Cho phép methods
  allowHeaders: ['Content-Type']      // Cho phép headers
}))

// 🧠 Cấu hình
const MODEL_API = 'http://127.0.0.1:8000/predict/by-url'  // Đổi thành by-url để tự extract
const WHOIS_API_KEY = 'ed1805e9487945dfbfb1ffcf9164fbb6'
const GEMINI_API_KEY = 'AIzaSyA4prdfdne3iM-k_98r7QxU4SS_i8WdMu8'
const APIFLASH_KEY = 'df65d3a2ce864a4781b3f11251c02ebb'

// ────────────────────────────────────────────────
// 🔹 Hàm phụ trợ
// ────────────────────────────────────────────────
function getDomain(url) {
  try {
    return new URL(url).hostname
  } catch {
    return url
  }
}

function calculateWhoisScore(data) {
  if (!data || !data.domain_registered) return 0
  const createDate = new Date(data.create_date)
  const now = new Date()
  const age = (now - createDate) / (1000 * 3600 * 24 * 365)
  let score = 0

  if (age > 5) score += 4
  else if (age > 1) score += 2
  if (Array.isArray(data.name_servers) && data.name_servers.length > 0) score += 2
  if (Array.isArray(data.domain_status) && data.domain_status.length > 0) score += 2
  if (data.domain_registrar && data.domain_registrar.registrar_name) score += 2

  return Math.min(score, 10)
}

function contentScore(content) {
  const lower = content.toLowerCase()
  if (lower.includes('lừa đảo') || lower.includes('mạo danh') || lower.includes('cá cược')) return 2
  if (lower.includes('mua bán') || lower.includes('khuyến mãi')) return 6
  return 9
}

// ────────────────────────────────────────────────
// 🔹 Route chính
// ────────────────────────────────────────────────
app.post('/api/analyze', async (c) => {
  const { url } = await c.req.json()  // Chỉ nhận URL

  // 1️⃣ Gửi URL đến mô hình ML (Python) để tự extract features và predict
  const modelRes = await fetch(MODEL_API, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url }),  // Gửi URL thay vì features
  })
  const modelData = await modelRes.json()
  const techScore = modelData.score_0_10 ?? 0

  // 2️⃣ Lấy WHOIS
  const domain = getDomain(url)
  const whoisRes = await fetch(
    `https://api.whoisfreaks.com/v1.0/whois?apiKey=${WHOIS_API_KEY}&whois=live&domainName=${domain}`
  )
  const whoisData = await whoisRes.json()
  const whoisScore = calculateWhoisScore(whoisData)

  // 3️⃣ Chụp ảnh trang web
  const screenshotUrl = `https://api.apiflash.com/v1/urltoimage?access_key=${APIFLASH_KEY}&wait_until=page_loaded&url=${encodeURIComponent(url)}`

  // 4️⃣ Phân tích nội dung trang bằng GEMINI (qua ảnh)
  const genAI = new GoogleGenerativeAI(GEMINI_API_KEY)
  const model = genAI.getGenerativeModel({ model: 'gemini-2.5-flash' })

  const prompt = `
  Bạn là chuyên gia phân tích an ninh mạng. 
  Dựa vào ảnh chụp trang web bên dưới, hãy mô tả nội dung chính của trang và cho biết:
  - Trang này có dấu hiệu lừa đảo, cá cược, hoặc mạo danh thương hiệu không?
  - Hay chỉ là một website thông thường?
  Trả lời ngắn gọn bằng tiếng Việt.
  `

  // 🧩 Lấy ảnh và mã hóa Base64 để gửi cho Gemini
  const imageBuffer = await fetch(screenshotUrl).then(res => res.arrayBuffer())
  const base64Image = Buffer.from(imageBuffer).toString('base64')

  const result = await model.generateContent([
    prompt,
    {
      inlineData: {
        mimeType: 'image/png',
        data: base64Image,
      },
    },
  ])

  const content = result.response.text() || 'Không phân tích được.'
  const contentScoreValue = contentScore(content)

  // 5️⃣ Tổng hợp điểm
  const totalScore = (
    techScore * 0.5 +
    whoisScore * 0.5 
  ).toFixed(1)
  
  const safety =
    totalScore >= 8 ? 'An toàn' :
    totalScore >= 5.5 ? 'Có vẻ an toàn' :
    totalScore >= 5 ? 'Cần thận trọng' :
    'Nguy hiểm'

  return c.json({
    url,
    techScore,
    whoisScore,
    contentScore: contentScoreValue,
    totalScore,
    safety,
    screenshot: screenshotUrl,
    whois: whoisData,
    contentAnalysis: content,
    features: modelData.features,  // Thêm features từ Python
  })
})

export default app
