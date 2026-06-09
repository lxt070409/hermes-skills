# Canvas Chibi 角色绘制模式

基于本次会话中构建的赛琳娜桌宠项目的 Canvas 绘制技法总结。

## 分层绘制顺序

每一层都是一个独立函数，被 `drawPet()` 按顺序调用：

```
drawHairBack()     → 后层头发（长发波浪，延伸至身体以下）
drawBody()         → 上身 + 领口装饰
drawDress()        → 裙摆 + 花边 + 装饰音符 + 双臂
drawHairFront()    → 刘海 + 侧发垂丝
drawHead()         → 头型 + 腮红（肤色圆形 + 径向渐变）
drawFace()         → 眼睛 + 眉毛 + 嘴巴（根据 mood / action 变化）
drawHairAccessory() → 发饰（星星形状）
drawMusicalAura()  → 光晕
```

每层接收 `offsetY` 参数（来自呼吸相位 `sin(breathPhase) * 2`），实现整体呼吸动画。

## 眼睛绘制（关键表现力）

```js
// 左眼白
ctx.ellipse(cx - 22, cy + 2, 14, 16, 0, 0, Math.PI * 2);
// 左虹膜（径向渐变浅蓝 → 深蓝）
const irisGrad = ctx.createRadialGradient(cx - 25, cy - 2, 1, cx - 22, cy + 3, 12);
irisGrad.addColorStop(0, '#a0d8f8');
irisGrad.addColorStop(0.5, '#78c0e8');
irisGrad.addColorStop(1, '#5098c8');
// 左瞳孔（暗色椭圆）
ctx.ellipse(cx - 22, cy + 5, 5, 7, 0, 0, Math.PI * 2);
// 左上高光（白色小椭圆）
ctx.ellipse(cx - 26, cy - 3, 3, 3.5, 0, 0, Math.PI * 2);
// 右下小高光
ctx.ellipse(cx - 18, cy + 6, 1.5, 2, 0, 0, Math.PI * 2);
```

**眨眼动画**：闭眼时用 `ctx.arc()` 画两条向下的弧线替代椭圆。

**半闭眼（困倦）**：同上弧线，但弧度更平。

## 头发绘制（贝塞尔曲线 + 渐变）

```js
// 刘海
ctx.moveTo(cx - 50, cy - 15);
ctx.quadraticCurveTo(cx - 25, cy - 62, cx, cy - 58);
ctx.quadraticCurveTo(cx + 25, cy - 62, cx + 50, cy - 15);
ctx.quadraticCurveTo(cx + 40, cy - 30, cx, cy - 28);
ctx.quadraticCurveTo(cx - 40, cy - 30, cx - 50, cy - 15);

const hairGrad = ctx.createLinearGradient(cx - 50, cy - 60, cx + 50, cy - 20);
hairGrad.addColorStop(0, '#d0e4f8');    // 浅蓝
hairGrad.addColorStop(0.3, '#b8d4f0');
hairGrad.addColorStop(0.6, '#9ec0e8');
hairGrad.addColorStop(1, '#8ab4e0');    // 深蓝
```

后层头发利用 `quadraticCurveTo` 绘制长波浪延伸至裙子下方，制造长发及腰的视觉效果。

## 裙子绘制

```js
// 裙摆：从腰部向下延伸的贝塞尔曲线
ctx.moveTo(cx - 28, cy + 5);
ctx.quadraticCurveTo(cx - 50, cy + 30, cx - 45, cy + 65);
ctx.quadraticCurveTo(cx - 40, cy + 90, cx - 25, cy + 100);
ctx.quadraticCurveTo(cx, cy + 110, cx + 25, cy + 100);
// …

// 花边：sin() 波动线
for (let i = 0; i <= 10; i++) {
  const t = i / 10;
  const px = cx - 40 + t * 80 + Math.sin(t * Math.PI * 4) * 6;
  const py = cy + 95 + Math.sin(t * Math.PI * 4) * 4;
}

// 装饰音符（透明度 0.4）
ctx.fillText('♪', nx, ny);
```

## 表情状态切换

| mood | 眉毛偏移 | 嘴型 | 眼睛 |
|------|----------|------|------|
| calm | 正常 | 柔和微笑 arc | 正常大眼 |
| happy | 上抬 (browY=-5) | 更大笑容 smile=1.2 | 正常 + 手中微光 |
| sleepy | 下移 (browY=0) | 浅笑 smile=0.3 | 半闭眼弧线 |
| playful | 正常 | 俏皮笑 arc 更宽 | 正常 |

## 动画状态机

```js
const state = {
  mood: 'calm',         // calm | happy | sleepy | playful
  action: 'idle',       // idle | sing | sleep | talk
  breathPhase: 0,       // 递增 → sin() 实现呼吸
  blinkTimer: 0,        // 帧计数器 → 3-5 秒眨眼
  isBlinking: false,
  speechVisible: false,
};
```

## 音符飘浮 CSS 特效

```css
.floating-note {
  animation: noteFloat 2s ease-out forwards;
}
@keyframes noteFloat {
  0%   { opacity: 0.8; transform: translateY(0) rotate(0deg); }
  50%  { opacity: 0.5; }
  100% { opacity: 0; transform: translateY(-60px) rotate(20deg); }
}
```

JS 端用 `div` 动态创建 + `setTimeout(() => div.remove(), 2200)` 管理生命周期。
