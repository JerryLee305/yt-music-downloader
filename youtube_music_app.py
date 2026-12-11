import streamlit as st
import yt_dlp
import os
import tempfile
import shutil
from pathlib import Path
import time

st.set_page_config(
    page_title="YouTube 音樂下載器",
    page_icon="🎵",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# 自訂樣式（適合手機）
st.markdown("""
<style>
    .main {
        padding: 1rem;
    }
    .stButton>button {
        width: 100%;
        height: 3rem;
        font-size: 1.1rem;
        border-radius: 10px;
    }
    .stTextInput>div>div>input {
        font-size: 1rem;
    }
    h1 {
        text-align: center;
        font-size: 1.8rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎵 YouTube 音樂下載器")
st.caption("貼上連結 → 選擇位置 → 下載音樂到手機")

# 輸入區域
url = st.text_input(
    "YouTube 連結",
    placeholder="貼上影片或播放清單網址...",
    help="支援單支影片或整個播放清單"
)

col1, col2 = st.columns(2)
with col1:
    audio_quality = st.selectbox("音質", ["192kbps (推薦)", "128kbps", "320kbps"], index=0)
with col2:
    download_subs = st.checkbox("同時下載字幕", value=False)

# 下載按鈕
if st.button("開始下載音樂", type="primary", use_container_width=True):
    if not url or "youtube.com" not in url and "youtu.be" not in url:
        st.error("請輸入有效的 YouTube 連結")
    else:
        # 建立暫存目錄
        temp_dir = tempfile.mkdtemp()
        output_template = os.path.join(temp_dir, "%(title)s.%(ext)s")
        
        # 音質對應
        quality_map = {
            "192kbps (推薦)": "192",
            "128kbps": "128",
            "320kbps": "320"
        }
        preferred_quality = quality_map[audio_quality]
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': output_template,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': preferred_quality,
            }],
            'noplaylist': False,  # 允許播放清單
            'ignoreerrors': True,
            'quiet': True,
            'no_warnings': True,
        }
        
        if download_subs:
            ydl_opts['writesubtitles'] = True
            ydl_opts['writeautomaticsub'] = True
            ydl_opts['subtitleslangs'] = ['zh-Hant', 'zh-TW', 'zh', 'en']
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        status_text.info("正在解析連結...")
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # 先取得資訊
                info = ydl.extract_info(url, download=False)
                
                if 'entries' in info:  # 播放清單
                    entries = [e for e in info['entries'] if e]
                    total = len(entries)
                    status_text.info(f"偵測到播放清單，共 {total} 首歌曲")
                    playlist_title = info.get('title', 'playlist')
                else:
                    entries = [info]
                    total = 1
                    status_text.info(f"準備下載：{info.get('title', 'Unknown')}")
                
                # 開始下載
                ydl.download([url])
                
                # 收集下載的檔案
                downloaded_files = list(Path(temp_dir).glob("*.mp3"))
                
                if not downloaded_files:
                    st.error("沒有成功下載任何檔案，請檢查連結是否有效")
                else:
                    status_text.success(f"成功下載 {len(downloaded_files)} 首歌曲！")
                    progress_bar.progress(100)
                    
                    st.subheader("下載完成")
                    st.info("點擊下方按鈕即可將音樂存到手機「下載」資料夾")
                    
                    for i, file_path in enumerate(downloaded_files):
                        with open(file_path, "rb") as f:
                            st.download_button(
                                label=f"⬇️ {file_path.name}",
                                data=f.read(),
                                file_name=file_path.name,
                                mime="audio/mpeg",
                                use_container_width=True,
                                key=f"dl_{i}"
                            )
                    
                    if download_subs:
                        sub_files = list(Path(temp_dir).glob("*.vtt")) + list(Path(temp_dir).glob("*.srt"))
                        if sub_files:
                            st.caption("字幕檔案：")
                            for sub in sub_files:
                                with open(sub, "rb") as f:
                                    st.download_button(
                                        label=f"📝 {sub.name}",
                                        data=f.read(),
                                        file_name=sub.name,
                                        mime="text/plain",
                                        use_container_width=True,
                                        key=f"sub_{sub.name}"
                                    )
        
        except Exception as e:
            st.error(f"下載失敗：{str(e)}")
            st.caption("常見原因：影片已被刪除、地區限制、或播放清單過大")
        
        finally:
            # 清理暫存檔
            try:
                shutil.rmtree(temp_dir)
            except:
                pass

# 使用說明
with st.expander("📱 使用說明（給手機用戶）"):
    st.markdown("""
    1. 把 YouTube 影片或播放清單連結貼到上方
    2. 選擇音質後按「開始下載」
    3. 等待處理完成
    4. 點擊出現的下載按鈕，音樂就會存到手機的「下載」資料夾
    
    **注意事項：**
    - 播放清單建議一次不要超過 50 首（避免超時）
    - 下載完成後請盡快點擊下載按鈕（暫存檔會自動清除）
    - 僅供個人學習使用，請尊重版權
    """)

st.markdown("---")
st.caption("本工具僅供個人使用 • 請勿用於商業或侵權用途")
