import google.generativeai as genai

genai.configure(api_key="AIzaSyA4prdfdne3iM-k_98r7QxU4SS_i8WdMu8")

def explain_result(url, features, prediction, probability):
    prompt = f"""
    Dưới đây là thông tin của một website:

    URL: {url}
    Đặc trưng: {features}
    Kết quả mô hình: {prediction} (xác suất: {probability:.2f})

    Hãy giải thích ngắn gọn lý do tại sao mô hình lại đưa ra kết quả này,
    và đưa ra lời khuyên cho người dùng (ví dụ: an toàn / nên cẩn thận / nguy cơ cao).
    """

    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    return response.text
