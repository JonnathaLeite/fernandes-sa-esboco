<?php
/**
 * Funções do tema Fernandes & Sá Advocacia.
 *
 * Os textos e o visual das páginas vêm da pasta fonte/ do projeto; os artigos
 * do blog são posts normais do WordPress.
 *
 * @package FernandesSa
 */

defined( 'ABSPATH' ) || exit;

const FS_VERSAO = '{{ versao }}';

/**
 * Páginas criadas na ativação do tema. O slug define o modelo usado
 * (page-servicos.php para a página "servicos", e assim por diante).
 */
const FS_PAGINAS = array(
{{ paginas_php }}
);

/**
 * Recursos básicos do tema.
 */
function fs_configurar_tema() {
	add_theme_support( 'title-tag' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'html5', array( 'search-form', 'gallery', 'caption', 'style', 'script' ) );
	add_image_size( 'fs-capa', 1200, 675, true );
}
add_action( 'after_setup_theme', 'fs_configurar_tema' );

/**
 * CSS e JavaScript do site.
 */
function fs_carregar_recursos() {
	$base = get_template_directory_uri() . '/assets';
	wp_enqueue_style( 'fs-estilo', $base . '/css/estilo.css', array(), FS_VERSAO );

	foreach ( array( {{ scripts_php }} ) as $nome ) {
		wp_enqueue_script(
			'fs-' . $nome,
			$base . '/js/' . $nome . '.js',
			array(),
			FS_VERSAO,
			array( 'strategy' => 'defer' )
		);
	}
}
add_action( 'wp_enqueue_scripts', 'fs_carregar_recursos' );

/**
 * Ícone, fonte pré-carregada e dados estruturados do escritório.
 */
function fs_cabecalho_extra() {
	$base = get_template_directory_uri() . '/assets';
	printf( '<link rel="icon" href="%s" type="image/svg+xml" />' . "\n", esc_url( $base . '/img/favicon.svg' ) );
	printf( '<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin />' . "\n", esc_url( $base . '/fontes/dmsans.woff2' ) );
	echo '<meta name="theme-color" content="#792930" />' . "\n";
	$dados = <<<'JSON'
{{ dados_estruturados }}
JSON;
	echo '<script type="application/ld+json">' . $dados . '</script>' . "\n"; // phpcs:ignore WordPress.Security.EscapeOutput -- JSON fixo do tema.
}
add_action( 'wp_head', 'fs_cabecalho_extra', 1 );

/**
 * Marca o item do menu correspondente à página aberta.
 *
 * @param string $chave Chave da página (inicio, servicos, blog...).
 */
function fs_pagina_atual( $chave ) {
	switch ( $chave ) {
		case 'inicio':
			$atual = is_front_page();
			break;
		case 'blog':
			$atual = is_home() || is_singular( 'post' ) || is_category() || is_tag() || is_date();
			break;
		default:
			$atual = is_page( $chave );
	}
	if ( $atual ) {
		echo ' aria-current="page"';
	}
}

/**
 * Endereço da página de artigos.
 *
 * @return string
 */
function fs_link_blog() {
	$id = (int) get_option( 'page_for_posts' );
	return $id ? get_permalink( $id ) : home_url( '/blog/' );
}

/**
 * Endereço de um artigo pelo slug; sem o artigo, leva ao blog.
 *
 * @param string $slug Slug do post.
 * @return string
 */
function fs_link_artigo( $slug ) {
	$post = get_page_by_path( $slug, OBJECT, 'post' );
	return $post ? get_permalink( $post ) : fs_link_blog();
}

/**
 * Tema do artigo: a primeira categoria do post.
 *
 * @return string
 */
function fs_tema_do_artigo() {
	$categorias = get_the_category();
	return $categorias ? $categorias[0]->name : 'Artigo';
}

/**
 * Imagem de capa do artigo: a imagem destacada ou, para os artigos importados,
 * a capa que já vem com o tema (assets/img/blog/<slug>.webp).
 *
 * @param string $classe Classe CSS da imagem.
 */
function fs_imagem_do_artigo( $classe = '' ) {
	if ( has_post_thumbnail() ) {
		the_post_thumbnail(
			'fs-capa',
			array(
				'class'   => $classe,
				'alt'     => '',
				'loading' => 'lazy',
			)
		);
		return;
	}
	$slug    = get_post_field( 'post_name' );
	$arquivo = '/assets/img/blog/' . $slug . '.webp';
	if ( ! file_exists( get_template_directory() . $arquivo ) ) {
		$arquivo = '/assets/img/compartilhar.webp';
	}
	printf(
		'<img class="%s" src="%s" alt="" width="1200" height="675" loading="lazy" />',
		esc_attr( $classe ),
		esc_url( get_template_directory_uri() . $arquivo )
	);
}

/**
 * Tempo estimado de leitura do post atual.
 *
 * @return string
 */
function fs_tempo_leitura() {
	$palavras = str_word_count( wp_strip_all_tags( get_the_content() ) );
	return max( 1, (int) ceil( $palavras / 200 ) ) . ' min';
}

/**
 * Na ativação: cria as páginas do site, define a Home e a página do blog
 * e ativa links amigáveis (/servicos/ em vez de ?page_id=).
 */
function fs_preparar_site() {
	$ids = array();
	foreach ( FS_PAGINAS as $slug => $titulo ) {
		$pagina = get_page_by_path( $slug );
		if ( $pagina ) {
			$ids[ $slug ] = $pagina->ID;
			continue;
		}
		$ids[ $slug ] = wp_insert_post(
			array(
				'post_title'  => $titulo,
				'post_name'   => $slug,
				'post_type'   => 'page',
				'post_status' => 'publish',
			)
		);
	}

	update_option( 'show_on_front', 'page' );
	update_option( 'page_on_front', $ids['inicio'] );
	update_option( 'page_for_posts', $ids['blog'] );

	if ( ! get_option( 'permalink_structure' ) ) {
		update_option( 'permalink_structure', '/%postname%/' );
	}
	flush_rewrite_rules();
}
add_action( 'after_switch_theme', 'fs_preparar_site' );
