<script setup>
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";

const route = useRoute();
const url = ref("congsv.vinhuni.edu.vn");
const isAnalyzing = ref(false);
const analysisResult = ref(null);
const screenshot = ref(null);

// Nhận URL từ query khi component mount
onMounted(() => {
  if (route.query.url) {
    url.value = route.query.url;
    // Tự động phân tích khi nhận được URL
    analyzeWebsite();
  }
});

// Function để gọi API phân tích
const analyzeWebsite = async () => {
  if (!url.value) return;
  
  isAnalyzing.value = true;
  
  try {
    // Gọi API phân tích (thay đổi URL API theo backend của bạn)
    const response = await fetch('/api/analyze', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ url: url.value })
    });
    
    const data = await response.json();
    
    // Cập nhật kết quả phân tích AI
    analysisResult.value = {
      safe: data.totalScore >= 7,
      status: data.safety || 'Đang phân tích',
      riskLevel: Math.round(10 - data.totalScore), // Chuyển đổi từ totalScore sang riskLevel
      findings: parseContentAnalysis(data.contentAnalysis),
      timestamp: new Date().toLocaleString('vi-VN'),
      contentAnalysis: data.contentAnalysis,
      techScore: data.techScore,
      whoisScore: data.whoisScore,
      contentScore: data.contentScore,
      totalScore: data.totalScore
    };
    
    // Cập nhật báo cáo từ whois và features
    updateReports(data);
    
    // Cập nhật screenshot
    if (data.screenshot) {
      screenshot.value = data.screenshot;
    }
    
    // Thêm vào lịch sử
    history.value.unshift({
      desc: `Phân tích URL '${url.value}' - ${data.safety}`,
      time: new Date().toLocaleString('vi-VN'),
      riskLevel: Math.round(10 - data.totalScore)
    });
    
  } catch (error) {
    console.error('Error analyzing website:', error);
    // Hiển thị thông báo lỗi
    analysisResult.value = {
      safe: false,
      status: 'Lỗi khi phân tích',
      riskLevel: 10,
      findings: ['Không thể kết nối đến server'],
      timestamp: new Date().toLocaleString('vi-VN')
    };
  } finally {
    isAnalyzing.value = false;
  }
};

// Function để parse contentAnalysis thành các findings
const parseContentAnalysis = (contentAnalysis) => {
  if (!contentAnalysis) return ['Chưa có thông tin phân tích'];
  
  const findings = [];
  
  // Tách nội dung thành các phần chính
  if (contentAnalysis.includes('không có dấu hiệu lừa đảo')) {
    findings.push('Không phát hiện dấu hiệu lừa đảo');
  }
  
  if (contentAnalysis.includes('website dịch vụ công cụ bảo mật')) {
    findings.push('Trang web dịch vụ bảo mật hợp pháp');
  }
  
  if (contentAnalysis.includes('chống lại các hình thức lừa đảo')) {
    findings.push('Mục đích tích cực - chống lừa đảo');
  }
  
  if (contentAnalysis.includes('website thông thường')) {
    findings.push('Trang web hoạt động bình thường');
  }
  
  // Nếu không có findings cụ thể, lấy câu đầu tiên
  if (findings.length === 0) {
    const firstSentence = contentAnalysis.split('.')[0];
    findings.push(firstSentence);
  }
  
  return findings;
};

// Function để cập nhật báo cáo từ API data
const updateReports = (data) => {
  const newReports = [];
  
  // Thêm thông tin từ whois
  if (data.whois) {
    newReports.push({
      provider: "WHOIS Info",
      info: "Tên miền đăng ký",
      result: data.whois.domain_registered === 'yes' ? 'Đã đăng ký' : 'Chưa đăng ký'
    });
    
    if (data.whois.create_date) {
      newReports.push({
        provider: "Domain Age",
        info: "Ngày tạo",
        result: data.whois.create_date
      });
    }
    
    if (data.whois.domain_registrar?.registrar_name) {
      newReports.push({
        provider: "Registrar",
        info: "Nhà đăng ký",
        result: data.whois.domain_registrar.registrar_name
      });
    }
  }
  
  // Thêm điểm số từ phân tích
  newReports.push({
    provider: "Technical Analysis",
    info: "Điểm kỹ thuật",
    result: `${data.techScore}/10`
  });
  
  newReports.push({
    provider: "Content Analysis",
    info: "Điểm nội dung", 
    result: `${data.contentScore}/10`
  });
  
  newReports.push({
    provider: "Overall Score",
    info: "Tổng điểm",
    result: `${data.totalScore}/10`
  });
  
  reports.value = newReports;
};

const history = ref([]);

const reports = ref([]);
</script>

<template>
  <div class="min-h-screen bg-gray-50 text-gray-800 px-6 py-10">
    <!-- Header -->
    <div class="text-center mb-10">
      <h1 class="text-3xl text-gray-900 mb-2">
        Công cụ nhận diện web lừa đảo
      </h1>
      <p class="text-gray-600">
        Đánh giá rủi ro trang web bằng AI, kèm ghi hình trực tiếp và các báo cáo tìm thấy.
      </p>
    </div>

    <!-- Input -->
    <div class="flex justify-center mb-8">
      <input
        v-model="url"
        type="text"
        placeholder="congsv.vinhuni.edu.vn"
        class="w-1/2 px-4 py-2 border rounded-l-lg focus:ring-2 focus:ring-teal-500 outline-none"
      />
      <button
        class="bg-teal-600 text-white px-5 py-2 rounded-r-lg hover:bg-teal-700"
        @click="analyzeWebsite"
        :disabled="isAnalyzing"
      >
        {{ isAnalyzing ? '⏳ Đang phân tích...' : '🔍 Phân tích' }}
      </button>
    </div>

    <!-- Main content grid -->
    <div class="grid md:grid-cols-2 gap-8 max-w-6xl mx-auto">
      <!-- Phân tích AI -->
      <div class="bg-white rounded-2xl shadow p-6">
        <h2 class="text-lg font-semibold mb-4 flex items-center gap-2">
          ⚙️ Phân tích AI
        </h2>
        
        <!-- Hiển thị kết quả phân tích -->
        <div v-if="analysisResult" class="flex flex-col items-center mb-4">
          <div
            class="flex items-center justify-center w-20 h-20 rounded-full text-4xl mb-2"
            :class="analysisResult.safe ? 'bg-green-50 text-green-600' : 'bg-red-50 text-red-600'"
          >
            {{ analysisResult.safe ? '✓' : '⚠' }}
          </div>
          <p class="font-medium text-gray-700 italic">{{ analysisResult.status }}</p>
        </div>

        <div v-if="analysisResult" class="space-y-3">
          <!-- Điểm số chi tiết -->
          <div class="grid grid-cols-2 gap-2 text-sm">
            <div class="bg-blue-50 p-2 rounded">
              <span class="font-semibold">Kỹ thuật:</span> {{ analysisResult.techScore }}/10
            </div>
            <div class="bg-green-50 p-2 rounded">
              <span class="font-semibold">WHOIS:</span> {{ analysisResult.whoisScore }}/10
            </div>
            <div class="bg-purple-50 p-2 rounded">
              <span class="font-semibold">Nội dung:</span> {{ analysisResult.contentScore }}/10
            </div>
            <div class="bg-gray-50 p-2 rounded">
              <span class="font-semibold">Tổng:</span> {{ analysisResult.totalScore }}/10
            </div>
          </div>
          
          <div>
            <p class="font-semibold">
              🔸 Rủi ro: 
              <span 
                class="px-2 py-1 rounded"
                :class="analysisResult.riskLevel <= 3 ? 'bg-green-100 text-green-700' : 
                        analysisResult.riskLevel <= 6 ? 'bg-yellow-100 text-yellow-700' : 
                        'bg-red-100 text-red-700'"
              >
                {{ analysisResult.riskLevel }}/10
              </span>
            </p>
          </div>
          
          <div>
            <p class="font-semibold mb-1">🔹 Phát hiện:</p>
            <ul class="list-disc list-inside text-gray-600">
              <li v-for="finding in analysisResult.findings" :key="finding">{{ finding }}</li>
            </ul>
          </div>
          
          <!-- Hiển thị phân tích nội dung chi tiết -->
          <div v-if="analysisResult.contentAnalysis" class="mt-4">
            <p class="font-semibold mb-2">🔍 Phân tích chi tiết:</p>
            <div class="bg-gray-50 p-3 rounded text-sm text-gray-700 max-h-32 overflow-y-auto">
              {{ analysisResult.contentAnalysis }}
            </div>
          </div>
          
          <p class="text-sm text-gray-500">
            Tạo lúc: {{ analysisResult.timestamp }}
          </p>
        </div>

        <hr class="my-5" />

        <h3 class="font-semibold mb-2">📋 Lịch sử phân tích</h3>
        <div class="space-y-2 text-sm">
          <div
            v-for="(item, index) in history"
            :key="index"
            class="flex justify-between items-center bg-gray-50 rounded-lg px-3 py-2"
          >
            <div class="flex items-center gap-3">
              <span 
                class="px-2 py-0.5 rounded text-xs"
                :class="item.riskLevel <= 3 ? 'bg-green-100 text-green-700' : 
                        item.riskLevel <= 6 ? 'bg-yellow-100 text-yellow-700' : 
                        'bg-red-100 text-red-700'"
              >
                {{ item.riskLevel }}/10
              </span>
              <span>{{ item.desc }}</span>
            </div>
            <span class="text-gray-500 text-xs">{{ item.time }}</span>
          </div>
        </div>

        <div class="flex justify-center mt-4">
          <button
            class="bg-teal-600 text-white px-4 py-2 rounded-lg hover:bg-teal-700 transition"
            @click="analyzeWebsite"
            :disabled="isAnalyzing"
          >
            {{ isAnalyzing ? '⏳ Đang phân tích...' : '🔄 Phân tích lại' }}
          </button>
        </div>
      </div>

      <!-- Báo cáo -->
      <div class="bg-white rounded-2xl shadow p-6">
        <h2 class="text-lg font-semibold mb-4 flex items-center gap-2">
          📑 Báo cáo
        </h2>
        
        <table v-if="reports.length > 0" class="w-full text-sm border border-gray-200 rounded-lg overflow-hidden">
          <thead class="bg-gray-100 text-gray-700">
            <tr>
              <th class="py-2 px-3 text-left">Nhà cung cấp</th>
              <th class="py-2 px-3 text-left">Thông tin</th>
              <th class="py-2 px-3 text-left">Kết quả</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(r, i) in reports" :key="i" class="border-t">
              <td class="py-2 px-3">{{ r.provider }}</td>
              <td class="py-2 px-3">{{ r.info }}</td>
              <td
                class="py-2 px-3"
                :class="r.result.includes('An toàn') || r.result.includes('Đã đăng ký') ? 'text-green-600' : 'text-gray-600'"
              >
                {{ r.result }}
              </td>
            </tr>
          </tbody>
        </table>

        <div class="mt-8">
          <h3 class="font-semibold mb-3 flex items-center gap-2">
            🖼️ Ghi hình trực tiếp
          </h3>
          <div v-if="screenshot" class="border rounded-lg overflow-hidden">
            <img
              :src="screenshot"
              alt="Screenshot"
              class="w-full"
            />
          </div>
          <div v-else class="border rounded-lg p-4 text-center text-gray-500">
            Chưa có ảnh chụp màn hình
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
body {
  font-family: "Inter", sans-serif;
}
</style>