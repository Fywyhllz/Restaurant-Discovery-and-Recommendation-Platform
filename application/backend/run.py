import uvicorn

if __name__ == "__main__":
    # 开发时可把 reload=True；Windows 下首次启动建议先 False
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
