const assert = require('node:assert/strict');
const { describe, it } = require('node:test');
const {
  calculateEstimate,
  calculateEngagement,
  estimateReach,
  formatKRW,
  getConfidence,
  getInfluenceGrade,
  validateInput
} = require('../scripts/calculator.js');

const profile = {
  platform: 'Instagram',
  format: 'feed',
  followers: 10000,
  views: 4000,
  likes: 500,
  comments: 10,
  category: '뷰티',
  difficulty: '보통',
  usage: '없음',
  exclusive: '없음'
};

const personaScenarios = [
  {
    name: 'first-time micro creator without metrics',
    input: { ...profile, followers: 2500, views: null, likes: null, comments: null },
    confidence: '낮음'
  },
  {
    name: 'beauty creator offering usage rights',
    input: {
      ...profile,
      followers: 32000,
      format: 'shorts',
      usage: '3개월',
      category: '뷰티'
    },
    confidence: '높음'
  },
  {
    name: 'TikTok creator whose views exceed followers',
    input: {
      ...profile,
      platform: 'TikTok',
      followers: 8000,
      views: 24000,
      likes: 1100,
      comments: 90
    },
    confidence: '높음'
  },
  {
    name: 'YouTube long-form creator with high production effort',
    input: {
      ...profile,
      platform: 'YouTube',
      format: 'longform',
      followers: 80000,
      difficulty: '높음'
    },
    confidence: '높음'
  },
  {
    name: 'food blogger using the blog-post format',
    input: {
      ...profile,
      platform: 'Blog',
      format: 'blog',
      followers: 12000,
      category: '식품'
    },
    confidence: '높음'
  },
  {
    name: 'early-stage Instagram creator with engagement only',
    input: {
      ...profile,
      followers: 4500,
      views: null,
      likes: 300,
      comments: 15
    },
    confidence: '보통'
  },
  {
    name: 'travel creator with a complete profile',
    input: {
      ...profile,
      followers: 54000,
      views: 21000,
      likes: 1800,
      comments: 120,
      category: '여행'
    },
    confidence: '높음'
  },
  {
    name: 'premium creator checking exclusivity costs',
    input: {
      ...profile,
      followers: 280000,
      usage: '영구',
      exclusive: '6개월'
    },
    confidence: '높음'
  },
  {
    name: 'lifestyle creator with follower-based reach estimate',
    input: {
      ...profile,
      platform: 'Instagram',
      followers: 18000,
      views: null,
      likes: null,
      comments: null,
      category: '라이프스타일'
    },
    confidence: '낮음'
  },
  {
    name: 'agency reviewer comparing a simple story placement',
    input: {
      ...profile,
      platform: 'Instagram',
      format: 'story',
      followers: 67000,
      views: 31000,
      likes: 2200,
      comments: 140,
      difficulty: '낮음'
    },
    confidence: '높음'
  }
];

describe('creator rate calculator', () => {
  it('calculates valid estimates for 10 distinct synthetic persona scenarios', () => {
    assert.equal(personaScenarios.length, 10);
    for (const { input, confidence } of personaScenarios) {
      const estimate = calculateEstimate(input);
      assert.equal(estimate.confidence, confidence);
      assert.ok(estimate.minimumPrice <= estimate.recommendedPrice);
      assert.ok(estimate.recommendedPrice <= estimate.maximumPrice);
      assert.equal(estimate.recommendedPrice % 1000, 0);
    }
  });

  it('validates required and optional numeric metrics', () => {
    assert.equal(validateInput(profile).followers, 10000);
    assert.throws(() => validateInput(null), /입력값/);
    assert.throws(() => validateInput({ ...profile, platform: 'unknown' }), /플랫폼/);
    assert.throws(() => validateInput({ ...profile, followers: 0 }), /팔로워/);
    assert.throws(() => validateInput({ ...profile, followers: 'many' }), /팔로워/);
    assert.throws(() => validateInput({ ...profile, likes: -1 }), /좋아요/);
    assert.throws(() => validateInput({ ...profile, views: 1000000001 }), /조회수/);
    assert.throws(() => validateInput({ ...profile, format: 'unknown' }), /콘텐츠 형식/);
    assert.throws(() => validateInput({ ...profile, category: 'unknown' }), /카테고리/);
    assert.throws(() => validateInput({ ...profile, difficulty: 'unknown' }), /난이도/);
    assert.throws(() => validateInput({ ...profile, usage: 'unknown' }), /활용/);
    assert.throws(() => validateInput({ ...profile, exclusive: 'unknown' }), /독점/);
    assert.equal(validateInput({ ...profile, views: null }).views, null);
  });

  it('calculates engagement and view rates from followers', () => {
    assert.deepEqual(calculateEngagement(profile), {
      engagementRate: 5.1,
      viewRate: 40
    });
    assert.deepEqual(calculateEngagement({ followers: 0, likes: 0, comments: 0 }), {
      engagementRate: 0,
      viewRate: 0
    });
    assert.deepEqual(
      calculateEngagement({ followers: 10000, likes: null, comments: null, views: null }),
      { engagementRate: 0, viewRate: 0 }
    );
  });

  it('uses measured views before platform-based reach estimates', () => {
    assert.equal(estimateReach(profile), 4000);
    assert.equal(estimateReach({ ...profile, views: null }), 3500);
    assert.throws(() => estimateReach({ ...profile, platform: 'Unknown', views: null }), /플랫폼/);
  });

  it('assigns confidence and influence grades from available data', () => {
    assert.equal(getConfidence(profile), '높음');
    assert.equal(getConfidence({ ...profile, views: null }), '보통');
    assert.equal(getConfidence({ ...profile, views: null, likes: null, comments: null }), '낮음');
    assert.equal(getInfluenceGrade(9999), 'Starter');
    assert.equal(getInfluenceGrade(10000), 'Growing');
    assert.equal(getInfluenceGrade(50000), 'Established');
    assert.equal(getInfluenceGrade(250000), 'Premium');
  });

  it('returns a rounded price range and adjusts it for campaign conditions', () => {
    const basic = calculateEstimate(profile);
    const rights = calculateEstimate({ ...profile, usage: '영구', exclusive: '6개월' });

    assert.ok(basic.minimumPrice <= basic.recommendedPrice);
    assert.ok(basic.recommendedPrice <= basic.maximumPrice);
    assert.equal(basic.recommendedPrice % 1000, 0);
    assert.ok(rights.recommendedPrice > basic.recommendedPrice);
    assert.equal(basic.confidence, '높음');
    assert.equal(basic.grade, 'Growing');
  });

  it('formats KRW amounts for Korean display', () => {
    assert.match(formatKRW(1234567), /1,234,567/);
    assert.throws(() => formatKRW(-1), /금액/);
  });
});
