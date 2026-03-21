source 'https://rubygems.org'

# Gemfileの冒頭に追記
if RUBY_VERSION >= "3.2"
  unless String.method_defined?(:tainted?)
    class Object
      def tainted?; false; end
      def untaint; self; end
    end
  end
end

group :jekyll_plugins do
  gem 'jekyll'
  gem 'jekyll-feed'
  gem 'jekyll-sitemap'
  gem 'jekyll-redirect-from'
  gem 'jemoji'
  gem 'webrick', '~> 1.8'
end

gem "csv"
gem "bigdecimal"
gem "base64"
gem "mutex_m"
gem "tzinfo-data"
gem "jekyll-gist"
gem "jekyll-paginate"
gem "jekyll-include-cache"