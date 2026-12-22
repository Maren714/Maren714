# Hi, I'm Maren

Network Engineering sophomore at **Guilin University of Technology** (Asia Pacific Institute of Information Technology, GACIT), also minoring in **Language Intelligence** at the School of Foreign Languages.

I'm interested in the intersection of networking, security, and machine learning — especially AI security, network intrusion detection, and writing technical work clearly in English and Chinese.

## Interests

- AI safety / AI security: AI misuse & cyber-risk evaluation, agent security, AI control
- Network security, machine learning, distributed systems
- Clear technical writing in English and Chinese

## Projects

### 1. Network Traffic Anomaly Detection (in progress)

A reproducible study of machine-learning baselines on public network intrusion datasets (CICIDS2017 / UNSW-NB15), with attention to class imbalance, feature redundancy, and data leakage.

**Status:** Week 1 started (December 2026) — first CICIDS2017 sample downloaded and EDA done; no models trained yet. Code, data notes and weekly logs: [network-traffic-anomaly-detection](https://github.com/Maren714/network-traffic-anomaly-detection).

### 2. MACSATech: four-site enterprise network (Cisco Packet Tracer)

Four-person course project; I led the design and implementation.

- Designed a hub-and-spoke WAN connecting Beijing, Shanghai, Chongqing, and Tianjin.
- Planned VLSM addressing: four /24 LANs and three /30 WAN links.
- Configured Cisco 2911 routers and 2960 switches with static routing and return routes, plus servers, a wireless AP, and wired IoT devices.
- Verified the design with `show ip route`, `show ip interface brief`, ping, and a TTL=126 two-router path; explained the first-ping ARP loss (3/4).
- Wrote the 34-page English report (4,111 words); the Packet Tracer file was confirmed by the professor.

### 3. Lifestyle Fitness Center Management System (Python standard library)

Four-person course project. I implemented the **Front Desk** module ([source](projects/lifestyle-fitness-center/Lifestyle_Fitness_Center.py)):

- member registration (writes four data files), renewal, check-in/check-out, payments and receipts, attendance, member list;
- 16 input validations, ID generation, date checks, duplicate prevention, error handling, and audit-oriented records.

## Writing

- 4,111-word English network design report (MACSATech)
- 28-page English Python programming report (Lifestyle Fitness Center)

## Contact

- GitHub: https://github.com/Maren714

---

## 中文简介

我是桂林理工大学亚太信息技术学院网络工程专业大二学生，同时辅修外国语学院语言智能微专业。做过四站点企业网设计与 Packet Tracer 验证（四人小组，我负责设计和实现），也用 Python 标准库参与了健身中心管理系统的前台模块开发。目前正在筹备基于 CICIDS2017 / UNSW-NB15 的网络流量异常检测项目，关注 AI 安全与网络安全的交叉方向。
