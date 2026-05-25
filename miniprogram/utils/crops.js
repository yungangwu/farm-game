// utils/crops.js - 作物数据（与后端保持一致）

/**
 * 作物定义
 * stages: 成长阶段耗时(秒), 0=种子, 1=发芽, 2=成长, 3=成熟
 */
const CROPS = {
  baicai:    { id: 'baicai',    name: '白菜',   emoji: '🥬', seed_price: 10,  sell_price: 25,   grow_time: 30,   exp: 5,   min_level: 1,  season: 'all' },
  luobo:     { id: 'luobo',     name: '萝卜',   emoji: '🥕', seed_price: 15,  sell_price: 40,   grow_time: 60,   exp: 8,   min_level: 1,  season: 'all' },
  tudou:     { id: 'tudou',     name: '土豆',   emoji: '🥔', seed_price: 20,  sell_price: 55,   grow_time: 120,  exp: 12,  min_level: 2,  season: 'all' },
  xihongshi: { id: 'xihongshi', name: '番茄',   emoji: '🍅', seed_price: 30,  sell_price: 80,   grow_time: 180,  exp: 18,  min_level: 3,  season: 'all' },
  yumi:      { id: 'yumi',      name: '玉米',   emoji: '🌽', seed_price: 25,  sell_price: 70,   grow_time: 150,  exp: 15,  min_level: 2,  season: 'all' },
  caomei:    { id: 'caomei',    name: '草莓',   emoji: '🍓', seed_price: 50,  sell_price: 130,  grow_time: 300,  exp: 25,  min_level: 5,  season: 'spring' },
  xigua:     { id: 'xigua',     name: '西瓜',   emoji: '🍉', seed_price: 80,  sell_price: 200,  grow_time: 480,  exp: 40,  min_level: 8,  season: 'summer' },
  putao:     { id: 'putao',     name: '葡萄',   emoji: '🍇', seed_price: 60,  sell_price: 160,  grow_time: 360,  exp: 30,  min_level: 6,  season: 'summer' },
  pingguo:   { id: 'pingguo',   name: '苹果',   emoji: '🍎', seed_price: 45,  sell_price: 120,  grow_time: 240,  exp: 22,  min_level: 4,  season: 'autumn' },
  lizi:      { id: 'lizi',      name: '栗子',   emoji: '🌰', seed_price: 55,  sell_price: 150,  grow_time: 300,  exp: 28,  min_level: 6,  season: 'autumn' },
  xiangjiao: { id: 'xiangjiao', name: '香蕉',   emoji: '🍌', seed_price: 40,  sell_price: 110,  grow_time: 200,  exp: 20,  min_level: 4,  season: 'all' },
  mangguo:   { id: 'mangguo',   name: '芒果',   emoji: '🥭', seed_price: 70,  sell_price: 180,  grow_time: 360,  exp: 32,  min_level: 7,  season: 'summer' },
  xiangcai:  { id: 'xiangcai',  name: '香菜',   emoji: '🌿', seed_price: 8,   sell_price: 20,   grow_time: 20,   exp: 3,   min_level: 1,  season: 'all' },
  huahua:    { id: 'huahua',    name: '向日葵', emoji: '🌻', seed_price: 35,  sell_price: 90,   grow_time: 180,  exp: 18,  min_level: 3,  season: 'summer' },
  meigui:    { id: 'meigui',    name: '玫瑰',   emoji: '🌹', seed_price: 100, sell_price: 280,  grow_time: 540,  exp: 50,  min_level: 10, season: 'spring' },
  huanggua:  { id: 'huanggua',  name: '黄瓜',   emoji: '🥒', seed_price: 18,  sell_price: 48,   grow_time: 90,   exp: 10,  min_level: 2,  season: 'summer' },
  nanhua:    { id: 'nanhua',    name: '南瓜',   emoji: '🎃', seed_price: 35,  sell_price: 95,   grow_time: 240,  exp: 22,  min_level: 4,  season: 'autumn' },
  luoboh:    { id: 'luobo_h',   name: '胡萝卜', emoji: '🥕', seed_price: 20,  sell_price: 55,   grow_time: 120,  exp: 14,  min_level: 2,  season: 'all' },
  dangan:    { id: 'dangan',    name: '灯笼椒', emoji: '🫑', seed_price: 30,  sell_price: 78,   grow_time: 160,  exp: 16,  min_level: 3,  season: 'all' },
  baidan:    { id: 'baidan',    name: '鸡蛋果', emoji: '🥚', seed_price: 45,  sell_price: 120,  grow_time: 200,  exp: 20,  min_level: 4,  season: 'spring' },
  luyin:     { id: 'luyin',     name: '绿茵草', emoji: '🌱', seed_price: 5,   sell_price: 12,   grow_time: 15,   exp: 2,   min_level: 1,  season: 'all' },
  guazhi:    { id: 'guazhi',    name: '瓜子',   emoji: '🫘', seed_price: 15,  sell_price: 40,   grow_time: 60,   exp: 8,   min_level: 1,  season: 'summer' },
  liushu:    { id: 'liushu',    name: '柳树',   emoji: '🌳', seed_price: 200, sell_price: 500,  grow_time: 720,  exp: 60,  min_level: 15, season: 'spring' },
  meihua:    { id: 'meihua',    name: '梅花',   emoji: '🌸', seed_price: 150, sell_price: 400,  grow_time: 600,  exp: 50,  min_level: 12, season: 'winter' },
  xuesong:   { id: 'xuesong',   name: '雪松',   emoji: '🌲', seed_price: 250, sell_price: 650,  grow_time: 900,  exp: 70,  min_level: 18, season: 'winter' }
};

// 成长阶段名称
const STAGE_NAMES = ['种子', '发芽', '成长中', '已成熟'];

// 获取作物列表（按等级筛选）
function getCropList(minLevel = 1) {
  return Object.values(CROPS).filter(c => c.min_level <= minLevel);
}

// 获取单个作物
function getCrop(id) {
  return CROPS[id] || null;
}

// 获取成长阶段
function getStage(growTime, elapsed) {
  if (elapsed >= growTime) return 3; // 成熟
  const ratio = elapsed / growTime;
  if (ratio >= 0.66) return 2; // 成长中
  if (ratio >= 0.33) return 1; // 发芽
  return 0; // 种子
}

// 计算剩余时间
function getRemainTime(growTime, elapsed) {
  const remain = Math.max(0, growTime - elapsed);
  if (remain < 60) return `${Math.ceil(remain)}秒`;
  if (remain < 3600) return `${Math.ceil(remain / 60)}分钟`;
  return `${(remain / 3600).toFixed(1)}小时`;
}

// 获取阶段emoji（作物emoji根据阶段变化）
function getStageEmoji(crop, stage) {
  switch (stage) {
    case 0: return '🟫'; // 种子（泥土）
    case 1: return '🌱'; // 发芽
    case 2: return '🌿'; // 成长中
    case 3: return crop.emoji; // 成熟显示真实作物
    default: return '🟫';
  }
}

module.exports = {
  CROPS,
  STAGE_NAMES,
  getCropList,
  getCrop,
  getStage,
  getRemainTime,
  getStageEmoji
};
