# 📁 局域网文件传输

同一 WiFi 下，手机和电脑互传文件。**纯 Python，零依赖，单文件。**

## 使用

```bash
python server.py
```

浏览器打开 `http://你的IP:7788`，直接上传/下载文件。

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| PORT | 端口 | 7788 |
| TOKEN | 访问口令 | 123456 |
| SHARE_DIR | 共享目录 | ./shared |

```bash
PORT=9000 TOKEN=abc123 python server.py
```

## 功能

- 📤 手机/电脑上传文件
- 📥 浏览器直接下载
- 🔄 同名文件自动重命名
- 📱 手机浏览器直接访问

## License

MIT
