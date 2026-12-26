// Kotlin の解答ファイル (Main.kt) をエディタ (JetBrains の Kotlin LSP) に認識させるための Gradle 設定。
// 定義ジャンプや補完のためだけに使う。解答の実行は atcoder/ABC/scripts/run.py が kotlinc で直接行う。
//
// どの Main.kt もパッケージなしの fun main() を持つため、1 つのモジュールにまとめると重複定義のエラーになる。
// そこで Main.kt を含むフォルダを 1 つずつ別のサブプロジェクトとして登録する。
// 問題フォルダを増やしてもこのファイルを書き換える必要はない。
// ビルド設定はこのファイル 1 つにまとめ、build.gradle.kts は置かない。

buildscript {
    repositories { mavenCentral() }
    // kotlinc (SDKMAN) と同じバージョンにそろえる
    dependencies { classpath("org.jetbrains.kotlin:kotlin-gradle-plugin:2.5.0") }
}

rootProject.name = "algorithm_load"

// 退避した古い解答 (old/) とビルド成果物のフォルダは対象外にする
val ignoredDirNames = setOf("old", "build")

file("atcoder")
    .walkTopDown()
    .onEnter { it.name !in ignoredDirNames && !it.name.startsWith(".") }
    .filter { it.isFile && it.name == "Main.kt" }
    .map { it.parentFile }
    .sorted()
    .forEach { dir ->
        // 例: atcoder/ABC/contest_485/a -> サブプロジェクト名 atcoder_ABC_contest_485_a
        val name = dir.relativeTo(rootDir).invariantSeparatorsPath.replace('/', '_')
        include(name)
        project(":$name").projectDir = dir
    }

gradle.beforeProject {
    if (this == rootProject) return@beforeProject
    apply(plugin = "org.jetbrains.kotlin.jvm")
    repositories { mavenCentral() }
    // ビルド成果物を問題フォルダの中に作らず、リポジトリ直下の build/ にまとめる
    layout.buildDirectory.set(rootDir.resolve("build/${name}"))
    extensions.configure<org.jetbrains.kotlin.gradle.dsl.KotlinJvmProjectExtension> {
        // 問題フォルダ直下の .kt だけをソースにする (同じフォルダの Main.java や old/ の中は含めない)
        sourceSets.named("main") {
            kotlin.setSrcDirs(listOf(projectDir))
            kotlin.include("*.kt")
        }
    }
}
