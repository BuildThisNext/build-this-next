"use strict";
var __awaiter = (this && this.__awaiter) || function (thisArg, _arguments, P, generator) {
    function adopt(value) { return value instanceof P ? value : new P(function (resolve) { resolve(value); }); }
    return new (P || (P = Promise))(function (resolve, reject) {
        function fulfilled(value) { try { step(generator.next(value)); } catch (e) { reject(e); } }
        function rejected(value) { try { step(generator["throw"](value)); } catch (e) { reject(e); } }
        function step(result) { result.done ? resolve(result.value) : adopt(result.value).then(fulfilled, rejected); }
        step((generator = generator.apply(thisArg, _arguments || [])).next());
    });
};
var __importDefault = (this && this.__importDefault) || function (mod) {
    return (mod && mod.__esModule) ? mod : { "default": mod };
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.default = pullNews;
const axios_1 = __importDefault(require("axios"));
const firestore_1 = require("@google-cloud/firestore");
const fs_1 = __importDefault(require("fs"));
const path_1 = __importDefault(require("path"));
const firestore = new firestore_1.Firestore();
/**
 * Fetches recent news articles from the Event Registry API.
 *
 * This function sends a POST request to the Event Registry API to retrieve
 * recent news articles in English with a sentiment score between 0.5 and 1.
 * The articles are filtered to include news, press releases, and blog posts
 * from sources ranked in the 0 to 50 percentile.
 *
 * @returns {Promise<void>} A promise that resolves when the news articles are successfully fetched and processed.
 *
 * @throws {Error} Throws an error if the request fails or if there is an issue processing the response.
 */
function pullNews() {
    return __awaiter(this, void 0, void 0, function* () {
        var _a, _b;
        const options = {
            method: 'POST',
            url: 'https://eventregistry.org/api/v1/minuteStreamArticles',
            headers: {
                'Content-Type': 'application/json',
                'User-Agent': 'insomnia/10.3.0',
            },
            data: {
                query: {
                    $query: { lang: 'eng' },
                    $filter: {
                        dataType: ['news', 'pr', 'blog'],
                        startSourceRankPercentile: 0,
                        endSourceRankPercentile: 50,
                        minSentiment: 0.5,
                        maxSentiment: 1,
                    },
                },
                recentActivityArticlesUpdatesAfterMinsAgo: 30,
                apiKey: '08ac21f3-958a-4aa3-9a79-9ed3e72fb9d3',
            },
        };
        try {
            const response = yield axios_1.default.request(options);
            // Validate response structure
            if (!response.data || !response.data.recentActivityArticles) {
                console.log('Raw API response:', response.data);
                throw new Error('Unexpected API response structure');
            }
            const articles = ((_a = response.data.recentActivityArticles) === null || _a === void 0 ? void 0 : _a.activity) || [];
            console.log('Fetched articles:', articles);
            yield quickstart(articles);
            // Write the response data to a JSON file
            const filePath = path_1.default.join(__dirname, 'newsData.json');
            fs_1.default.writeFileSync(filePath, JSON.stringify(articles, null, 2));
            console.log('API response data written to newsData.json');
        }
        catch (error) {
            console.error('Error in pullNews:', error);
            if (axios_1.default.isAxiosError(error)) {
                console.error('API Error Details:', (_b = error.response) === null || _b === void 0 ? void 0 : _b.data);
            }
        }
    });
}
function quickstart(data) {
    return __awaiter(this, void 0, void 0, function* () {
        // Obtain a document reference.
        const currentDateTime = new Date().toISOString().replace(/[:.]/g, '-');
        const document = firestore.doc(`raw-news/${currentDateTime}`);
        // Enter new data into the document.
        yield document.set({ data });
        console.log('Entered new data into the document');
        // // Update an existing document.
        // await document.update({
        //   body: 'My first Firestore app',
        // });
        // console.log('Updated an existing document');
        // Read the document.
        const doc = yield document.get();
        console.log('Read the document');
        // // Delete the document.
        // await document.delete();
        // console.log('Deleted the document');
    });
}
//# sourceMappingURL=pullNews.js.map