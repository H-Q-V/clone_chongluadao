<script setup></script>
<template>
    <header class="w-full h-24 bg-primary-dark_header backdrop-blur-md">
    <div class="flex justify-between items-center h-full">
      <div class="pl-14 pr-14">
        <a href="">
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 537.4 585.03" width="50">
            <path fill="#22b36c"
              d="M519.96,195.04c-11.65-26.99-28.2-50.37-49.4-69.48-7.79-6.99-16.15-13.5-24.98-19.28l-2.25-1.45L468.07,0h-73.42l-17.35,76.23-3.78-.96c-23.86-6.1-50.04-9.16-77.76-9.16-43.54,0-83.94,7.07-120.01,21.05-35.99,13.9-67.48,33.9-93.66,59.44-26.11,25.54-46.59,56.23-60.73,91.25C7.15,272.87,0,312.16,0,354.49c0,34.06,5.7,65.47,16.87,93.26,11.16,27.79,27.23,52.13,47.88,72.3,20.56,20.16,45.47,36.07,73.9,47.23,28.44,11.25,60.41,17.19,95.03,17.67,1.77,.08,3.45,.08,5.14,.08,5.7,0,11.49-.16,17.35-.48v-53.5c-8.19,.64-15.42,.96-22.49,.96-33.82,0-64.18-7.55-90.21-22.57-26.11-14.94-46.83-36.07-61.53-62.66-14.62-26.59-22.09-57.6-22.09-92.3s5.78-66.75,17.11-95.43c11.41-28.68,27.79-53.74,48.68-74.62,20.88-20.81,46.11-37.03,74.86-48.36,28.76-11.33,60.81-17.03,95.27-17.03,23.78,0,46.03,3.13,66.11,9.16l3.45,1.04-23.86,105.07-4.98-6.91c-7.95-11.17-17.91-20.16-29.4-26.75-15.74-8.92-34.38-13.42-55.35-13.42s-40.73,4.58-57.35,13.5c-16.71,9-30.93,21.29-42.41,36.55-11.57,15.26-20.32,32.69-26.11,51.81-5.78,19.04-8.43,38.88-7.95,58.96,.32,23.62,4.66,44.42,12.93,61.77,8.19,17.27,19.28,30.85,33.1,40.32,13.74,9.48,29.48,14.22,46.83,14.22,12.69,0,24.82-2.73,36.07-8.11,11.41-5.46,22.09-13.82,31.89-24.9,7.15-8.03,13.98-17.91,20.32-29.32,1.21-2.17,2.41-4.42,3.62-6.67l-52.21-35.42-56.15,38.08,18.8-65.23-53.5-41.61,67.8-2.25,23.05-63.78,23.05,63.78,67.8,2.25-53.5,41.61,16.87,58.72c.08,.32,.24,.64,.32,.96,2.65,8.03,5.94,16.47,8.35,23.46,5.22,14.62,17.27,26.19,30.12,34.38,11.73,7.39,33.74,14.06,53.82,14.06,18.48,0,36.23-4.02,52.94-11.89s31.73-19.52,44.82-34.7c13.09-15.26,23.54-34.06,31.01-55.91,7.55-21.85,11.33-47.07,11.33-74.87,0-33.98-5.86-64.99-17.43-91.98Z" />
          </svg>
        </a>
      </div>


      <div class="">
        <ul class="flex gap-8">
          <li><a href="" class="text-white text-[18px] hover:text-gray-300">Tin tức</a></li>
          <li><a href="" class="text-white text-[18px] hover:text-gray-300">Tài nguyên</a></li>
          <li><a href="" class="text-white text-[18px] hover:text-gray-300">Bảng xếp hạng</a></li>
          <li><a href="" class="text-white text-[18px] hover:text-gray-300">Truyền thông</a></li>
          <li><a href="" class="text-white text-[18px] hover:text-gray-300">Đối tác</a></li>
        </ul>
      </div>
      <div class="w-[600px]">
        <ul class="flex gap-4 justify-end">
          <li
            class="group relative flex items-center bg-white h-12 rounded-full overflow-hidden transition-all duration-500 w-16 hover:w-24">
            <img src="../assets/vietnam.png" alt="VN"
              class="w-8 h-6 ml-4 transform transition-transform duration-500 group-hover:translate-x-0" />

            <img src="../assets/UK.png" alt="UK"
              class="w-8 h-6 ml-1 transform translate-x-10 transition-transform duration-500 group-hover:translate-x-0" />
          </li>


          <li class="flex items-center justify-center bg-primary-button_color_header h-12 px-6 border-b-4 border-green-500">
            <Button class="text-white">AI tư vấn</Button>
          </li>
          <li class="flex items-center justify-center bg-primary-button_color_header h-12 px-6 border-b-4 border-green-500">
            <Button class="text-white">Bảo vệ ngay</Button>
          </li>
          <li class="flex items-center justify-center bg-primary-button_color_header h-12 px-6 border-b-4 border-green-500">
            <Button class="text-white">Báo cáo</Button>
          </li>
        </ul>
      </div>
    </div>
  </header>
</template>
<style scoped>
</style>
