// ignore: unnecessary_import
// ignore_for_file: depend_on_referenced_packages

// ignore: unnecessary_import
import 'package:bloc/bloc.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
// ignore: duplicate_ignore
// ignore: depend_on_referenced_packages, unused_import
import 'package:meta/meta.dart';
import 'package:news_app/feature/explor/data/model/articles_model.dart';
import 'package:news_app/feature/home/data/home_repo.dart';

part 'home_state.dart';

class HomeCubit extends Cubit<HomeState> {
  HomeCubit() : super(HomeInitial());

  static HomeCubit get(context) => BlocProvider.of(context);

  Future<void> fetchPopularityNews() async {
    emit(HomeLoading());
    try {
      HomeRepo homeRepo = HomeRepo();
      var result = await homeRepo.getPopularityNews();

      result.fold(
        (failure) {
          print("ERROR: $failure");
          emit(HomeFailure(failure));
        },
        (articles) {
          print("COUNT: ${articles.articles?.length}");
          for (var e in articles.articles ?? []) {
            print("IMAGE => ${e.urlToImage}");
          }

          emit(HomeSuccess(articles));
        },
      );
    } catch (e) {
      print("EXCEPTION: $e");
      emit(HomeFailure(e.toString()));
    }
  }
}