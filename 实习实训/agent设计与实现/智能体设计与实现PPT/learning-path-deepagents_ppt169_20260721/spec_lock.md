<!-- ppt-master-schema: spec-lock/v1 -->
# Execution Lock

## canvas
- viewBox: 0 0 1280 720
- format: PPT 16:9

## communication
- audience: 《智能体设计与实现》课程教师与同学
- objective: 用 8–10 分钟解释整改逻辑并以代码、执行轨迹、跨会话用例和测试结果证明系统满足课程要求
- core_message: 项目已从普通 Python 类顺序调用升级为可审计、可持久化、可重复验证的 DeepAgents 学习路径系统
- consumption_mode: balanced

## mode
- mode: instructional

## visual_style
- visual_style: soft-rounded

## colors
- background: #F4F7FB
- surface: #FFFFFF
- primary: #132238
- accent: #176BFF
- secondary_accent: #00A9A5
- body_text: #31435A
- muted_text: #6D7F95
- border: #D8E2EE
- warning: #E67A19

## typography
- font_family: Microsoft YaHei, Arial, sans-serif
- title_family: Microsoft YaHei, Arial, sans-serif
- body_family: Microsoft YaHei, Arial, sans-serif
- code_family: Menlo, Consolas, monospace
- body: 18
- title: 36
- subtitle: 24
- annotation: 14
- cover_title: 58
- code: 16
- hero_number: 96

## icons
- library: none
- inventory: none; use numbered circles and monospace tool labels

## images
- toolchain_trace: images/02_toolchain_trace.png | source=user | pattern=#3 Right-third image + left text body | crop=no-crop
- memory_hit: images/02_memory_hit_section.png | source=user | pattern=#19 Image floating in whitespace with thin frame and caption | crop=no-crop
- validated_path: images/02_validated_path.png | source=user | pattern=#19 Image floating in whitespace with thin frame and caption | crop=no-crop

## page_rhythm
- P01: anchor
- P02: dense
- P03: anchor
- P04: dense
- P05: dense
- P06: anchor
- P07: dense
- P08: dense
- P09: dense
- P10: breathing

## pptx_structure
- mode: flat

## forbidden
- Mixing icon libraries
- `mask`, `<style>`, `class`, external CSS, `<foreignObject>`, `textPath`, `@font-face`, `<animate*>`, `<set>`, `<script>` / event attributes, `<iframe>`
- HTML named entities in text; write typography as raw Unicode and escape XML reserved characters
