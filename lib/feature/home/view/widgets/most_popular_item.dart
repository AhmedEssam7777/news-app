import 'package:flutter/material.dart';
import 'package:flutter_screenutil/flutter_screenutil.dart';
import 'package:go_router/go_router.dart';
import 'package:news_app/core/utils/app_router.dart';
import 'package:news_app/core/utils/app_style.dart';
import 'package:news_app/feature/explor/data/model/articles_model.dart';

class MostPopularItem extends StatelessWidget {
  const MostPopularItem({super.key, required this.articles});
  final List<ArticlesModel> articles;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 313.h,

      child: ListView.builder(
        padding: EdgeInsetsDirectional.only(start: 32.w, end: 8.w),
        scrollDirection: Axis.horizontal,
        itemCount: articles.length,
        itemBuilder: (context, index) => Row(
          children: [
            GestureDetector(
              onTap: () => GoRouter.of(
                context,
              ).push(AppRouter.articleView, extra: articles[index]),
              // onTap: () => ArticleView(article: articles[index]),
              child: SizedBox(
                width: 240.w,
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    ClipRRect(
                      borderRadius: BorderRadius.circular(10.r),
                      child: Image.network(
                        (articles[index].urlToImage != null &&
                                articles[index].urlToImage!.isNotEmpty)
                            ? articles[index].urlToImage!
                            : "https://via.placeholder.com/300x200",
                        fit: BoxFit.cover,
                        width: 240.w,
                        height: 230.h,
                        errorBuilder: (context, error, stackTrace) {
                          return Container(
                            width: 240.w,
                            height: 230.h,
                            color: Colors.grey[300],
                            child: const Icon(Icons.image, size: 40),
                          );
                        },
                      ),
                    ),
                    Text(
                      articles[index].title ?? '',
                      style: AppStyle.semiBold20,
                      overflow: TextOverflow.ellipsis,
                      maxLines: 2,
                    ),
                    Text(
                      articles[index].author ?? '',
                      style: AppStyle.regular14,
                    ),
                  ],
                ),
              ),
            ),
            SizedBox(width: 16.w),
          ],
        ),
      ),
    );
  }
}
