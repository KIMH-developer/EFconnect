import 'package:dio/dio.dart';

class ApiClient {
  ApiClient({this.tokenProvider, String? baseUrl})
      : dio = Dio(BaseOptions(
          baseUrl: baseUrl ??
              const String.fromEnvironment('API_BASE_URL',
                  defaultValue: 'http://10.0.2.2:8000/api/v1'),
          connectTimeout: const Duration(seconds: 10),
        )) {
    dio.interceptors.add(InterceptorsWrapper(onRequest: (options, handler) async {
      final token = await tokenProvider?.call();
      if (token != null) options.headers['Authorization'] = 'Bearer $token';
      handler.next(options);
    }));
  }

  final Dio dio;
  final Future<String?> Function()? tokenProvider;
}
