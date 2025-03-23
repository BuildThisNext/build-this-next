export interface NewsArticle {
  uri: string;
  url: string;
  title: string;
  body: string;
  source: {
    uri: string;
    dataType: string;
    title: string;
  };
  date: string;
  time: string;
  sentiment: number;
}

export interface NewsApiResponse {
  recentActivityArticles: {
    activity: NewsArticle[];
  };
}
