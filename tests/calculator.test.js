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

describe('creator rate calculator', () => {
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
