(function (root, factory) {
  const calculator = factory();
  if (typeof module === 'object' && module.exports) {
    module.exports = calculator;
  } else {
    root.CreatorRateCalculator = calculator;
  }
})(globalThis, function () {
  const platforms = {
    Instagram: { reachRate: 0.35, minimumPrice: 50000 },
    YouTube: { reachRate: 0.4, minimumPrice: 100000 },
    TikTok: { reachRate: 0.5, minimumPrice: 50000 },
    Blog: { reachRate: 0.25, minimumPrice: 30000 }
  };
  const formatFactors = { feed: 1, shorts: 1.2, story: 0.7, longform: 1.5, blog: 1.1 };
  const categoryFactors = {
    뷰티: 1.05,
    패션: 1.05,
    식품: 1,
    여행: 1.1,
    'IT / 테크': 1.1,
    라이프스타일: 1
  };
  const difficultyFactors = { 낮음: 1, 보통: 1.1, 높음: 1.3 };
  const usageRates = { 없음: 0, '1개월': 0.2, '3개월': 0.4, '6개월': 0.6, 영구: 1 };
  const exclusivityRates = { 없음: 0, '1개월': 0.2, '3개월': 0.4, '6개월': 0.6 };
  const cpm = 25000;

  function parseMetric(value, label, maximum) {
    if (value === null || value === undefined || value === '') return null;
    const number = Number(value);
    if (!Number.isFinite(number) || number < 0 || number > maximum) {
      throw new RangeError(`${label}은(는) 0 이상 ${maximum.toLocaleString('ko-KR')} 이하여야 합니다.`);
    }
    return number;
  }

  function validateInput(input) {
    if (!input || typeof input !== 'object') {
      throw new TypeError('계산에 필요한 입력값을 확인해 주세요.');
    }
    if (!Object.hasOwn(platforms, input.platform)) {
      throw new RangeError('활동 플랫폼을 확인해 주세요.');
    }
    if (!Object.hasOwn(formatFactors, input.format)) {
      throw new RangeError('콘텐츠 형식을 확인해 주세요.');
    }
    if (!Object.hasOwn(categoryFactors, input.category)) {
      throw new RangeError('광고 카테고리를 확인해 주세요.');
    }
    if (!Object.hasOwn(difficultyFactors, input.difficulty)) {
      throw new RangeError('제작 난이도를 확인해 주세요.');
    }
    if (!Object.hasOwn(usageRates, input.usage)) {
      throw new RangeError('2차 활용 기간을 확인해 주세요.');
    }
    if (!Object.hasOwn(exclusivityRates, input.exclusive)) {
      throw new RangeError('독점 기간을 확인해 주세요.');
    }

    const followers = Number(input.followers);
    if (!Number.isFinite(followers) || followers < 1 || followers > 100000000) {
      throw new RangeError('팔로워 수는 1명 이상 100,000,000명 이하여야 합니다.');
    }

    return {
      ...input,
      followers,
      views: parseMetric(input.views, '조회수', 1000000000),
      likes: parseMetric(input.likes, '좋아요 수', 1000000000),
      comments: parseMetric(input.comments, '댓글 수', 1000000000)
    };
  }

  function calculateEngagement(input) {
    const followers = Number(input.followers);
    if (!Number.isFinite(followers) || followers <= 0) {
      return { engagementRate: 0, viewRate: 0 };
    }
    const likes = Number(input.likes) || 0;
    const comments = Number(input.comments) || 0;
    const views = input.views === null || input.views === undefined || input.views === ''
      ? null
      : Number(input.views);
    return {
      engagementRate: Number((((likes + comments) / followers) * 100).toFixed(2)),
      viewRate: views === null ? 0 : Number(((views / followers) * 100).toFixed(2))
    };
  }

  function estimateReach(input) {
    if (input.views !== null && input.views !== undefined && input.views !== '') {
      return Number(input.views);
    }
    const platform = platforms[input.platform];
    if (!platform) throw new RangeError('활동 플랫폼을 확인해 주세요.');
    return Math.round(Number(input.followers) * platform.reachRate);
  }

  function getConfidence(input) {
    const knownMetrics = ['views', 'likes', 'comments']
      .filter(metric => input[metric] !== null && input[metric] !== undefined && input[metric] !== '')
      .length;
    if (knownMetrics === 3) return '높음';
    if (knownMetrics > 0) return '보통';
    return '낮음';
  }

  function getInfluenceGrade(followers) {
    const count = Number(followers);
    if (count < 10000) return 'Starter';
    if (count < 50000) return 'Growing';
    if (count < 200000) return 'Established';
    return 'Premium';
  }

  function roundToThousand(amount) {
    return Math.round(amount / 1000) * 1000;
  }

  function calculateEstimate(rawInput) {
    const input = validateInput(rawInput);
    const metrics = calculateEngagement(input);
    const reach = estimateReach(input);
    const baseImpression = (reach * cpm) / 1000;
    const engagementFactor = Math.min(1.5, 0.8 + metrics.engagementRate / 10);
    const categoryFactor = categoryFactors[input.category];
    const formatFactor = formatFactors[input.format];
    const difficultyFactor = difficultyFactors[input.difficulty];
    const usageAddOn = baseImpression * usageRates[input.usage];
    const exclusivityAddOn = baseImpression * exclusivityRates[input.exclusive];
    const adjustedPrice =
      baseImpression * engagementFactor * categoryFactor * formatFactor * difficultyFactor +
      usageAddOn +
      exclusivityAddOn;
    const platformMinimum = platforms[input.platform].minimumPrice;
    const recommendedPrice = Math.max(platformMinimum, roundToThousand(adjustedPrice));
    const minimumPrice = Math.min(
      recommendedPrice,
      Math.max(platformMinimum, roundToThousand(recommendedPrice * 0.8))
    );
    const maximumPrice = Math.max(recommendedPrice, roundToThousand(recommendedPrice * 1.2));

    return {
      ...metrics,
      reach,
      baseImpression: roundToThousand(baseImpression),
      engagementFactor: Number(engagementFactor.toFixed(2)),
      categoryFactor,
      formatFactor,
      difficultyFactor,
      usageAddOn: roundToThousand(usageAddOn),
      exclusivityAddOn: roundToThousand(exclusivityAddOn),
      recommendedPrice,
      minimumPrice,
      maximumPrice,
      confidence: getConfidence(input),
      grade: getInfluenceGrade(input.followers)
    };
  }

  function formatKRW(amount) {
    if (!Number.isFinite(amount) || amount < 0) {
      throw new RangeError('금액은 0원 이상이어야 합니다.');
    }
    return new Intl.NumberFormat('ko-KR', {
      style: 'currency',
      currency: 'KRW',
      maximumFractionDigits: 0
    }).format(amount);
  }

  return {
    calculateEstimate,
    calculateEngagement,
    estimateReach,
    formatKRW,
    getConfidence,
    getInfluenceGrade,
    validateInput
  };
});
